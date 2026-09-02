"""
catia_advanced_drawing_tools.py

Four MCP tools for yeadoer001/Catia-MCP-3D-2D:

1) catia_create_front_view_by_direction
2) catia_create_isometric_drawing_view
3) catia_create_datum_feature
4) catia_analyze_drawing_features

Drop this file into:
    catia_mcp/tools/catia_advanced_drawing_tools.py

The repository registry auto-discovers modules under catia_mcp.tools and calls
register_tools(mcp, ctx). No server.py edit is required.

Important Datum note
--------------------
Classic CATIA V5 Drafting Automation publicly exposes DrawingText, DrawingLeader,
DrawingGDT and generative-view APIs, but it does not expose a documented semantic
"Datum Feature" creation object/method comparable to the interactive Datum Feature
command. Therefore catia_create_datum_feature creates a native CATIA DrawingText
with a rectangular datum frame, an associative leader, and HeadTarget attachment to
real drawing geometry. It is a robust native drafting representation, but the result
explicitly reports semantic_datum_feature_created=False rather than pretending it is
an unavailable semantic object.
"""

from __future__ import annotations

import math
import os
from pathlib import Path
from typing import Any, Iterable, Optional, Sequence

try:
    from catia_mcp.connection import CATIAError, normalize_path, safe_str
except Exception:  # pragma: no cover - keeps the module importable in test/mocked envs
    class CATIAError(RuntimeError):
        pass

    def normalize_path(value: str) -> str:
        return os.path.abspath(os.path.expanduser(str(value)))

    def safe_str(value: Any) -> str:
        try:
            return str(value)
        except Exception:
            return ""


IMPLEMENTATION_VERSION = "advanced-drawing-tools-2026-09-02-v1"
_EPS = 1.0e-9


# ---------------------------------------------------------------------------
# Standard result + validation helpers
# ---------------------------------------------------------------------------


def _success(data: Any, warnings: Optional[list[str]] = None) -> dict[str, Any]:
    warning_list = list(warnings or [])
    return {
        "implementation_version": IMPLEMENTATION_VERSION,
        "ok": True,
        "status": "success_with_warnings" if warning_list else "success",
        "data": data,
        "warnings": warning_list,
    }


def _error(
    exc: BaseException | str,
    *,
    data: Any = None,
    warnings: Optional[list[str]] = None,
    status: str = "error",
) -> dict[str, Any]:
    result: dict[str, Any] = {
        "implementation_version": IMPLEMENTATION_VERSION,
        "ok": False,
        "status": status,
        "error": _format_error(exc),
        "warnings": list(warnings or []),
    }
    if data is not None:
        result["data"] = data
    return result


def _format_error(exc: BaseException | str) -> str:
    if isinstance(exc, str):
        return exc
    excepinfo = getattr(exc, "excepinfo", None)
    if excepinfo and len(excepinfo) >= 3 and excepinfo[2]:
        return str(excepinfo[2])
    return str(exc)


def _safe_attr(obj: Any, name: str, default: Any = None) -> Any:
    try:
        return getattr(obj, name)
    except Exception:
        return default


def _safe_count(collection: Any) -> Optional[int]:
    try:
        return int(collection.Count)
    except Exception:
        return None


def _finite(value: Any, name: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a finite number")
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a finite number") from exc
    if not math.isfinite(result):
        raise ValueError(f"{name} must be finite")
    return result


def _positive(value: Any, name: str) -> float:
    result = _finite(value, name)
    if result <= 0.0:
        raise ValueError(f"{name} must be > 0")
    return result


def _nonempty(value: Any, name: str) -> str:
    text = str(value).strip()
    if not text:
        raise ValueError(f"{name} cannot be empty")
    return text


def _vec3(value: Sequence[Any], name: str) -> tuple[float, float, float]:
    if isinstance(value, (str, bytes)) or len(value) != 3:
        raise ValueError(f"{name} must contain exactly three numeric values")
    return (
        _finite(value[0], f"{name}[0]"),
        _finite(value[1], f"{name}[1]"),
        _finite(value[2], f"{name}[2]"),
    )


def _point2(value: Sequence[Any], name: str) -> tuple[float, float]:
    if isinstance(value, (str, bytes)) or len(value) != 2:
        raise ValueError(f"{name} must contain exactly two numeric values")
    return (_finite(value[0], f"{name}[0]"), _finite(value[1], f"{name}[1]"))


def _dot(a: Sequence[float], b: Sequence[float]) -> float:
    return float(a[0] * b[0] + a[1] * b[1] + a[2] * b[2])


def _cross(a: Sequence[float], b: Sequence[float]) -> tuple[float, float, float]:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _norm(v: Sequence[float]) -> float:
    return math.sqrt(_dot(v, v))


def _normalize(v: Sequence[float], name: str) -> tuple[float, float, float]:
    length = _norm(v)
    if length <= _EPS:
        raise ValueError(f"{name} must not be a zero vector")
    return (v[0] / length, v[1] / length, v[2] / length)


def _projection_plane_vectors(
    sight_direction_xyz: Sequence[Any],
    up_direction_xyz: Sequence[Any],
) -> tuple[
    tuple[float, float, float],
    tuple[float, float, float],
    tuple[float, float, float],
]:
    """Return (V1, V2, normal) such that V1 x V2 == requested sight normal.

    CATIA DefineFrontView/DefineIsometricView consume two vectors that span the
    projection plane. Their cross product is the projection direction. The user-
    facing API is intentionally more intuitive: a sight direction (plane normal)
    plus an up direction.
    """
    n = _normalize(_vec3(sight_direction_xyz, "sight_direction_xyz"), "sight_direction_xyz")
    up_raw = _normalize(_vec3(up_direction_xyz, "up_direction_xyz"), "up_direction_xyz")

    # Remove the component parallel to the sight normal.
    d = _dot(up_raw, n)
    up_projected = (
        up_raw[0] - d * n[0],
        up_raw[1] - d * n[1],
        up_raw[2] - d * n[2],
    )
    v2 = _normalize(up_projected, "up_direction_xyz projected onto view plane")
    v1 = _normalize(_cross(v2, n), "derived view-right vector")

    # Numerical sanity: CATIA defines projection normal = V1 x V2.
    normal = _normalize(_cross(v1, v2), "derived projection normal")
    if _dot(normal, n) < 0.999999:
        v1 = (-v1[0], -v1[1], -v1[2])
        normal = _normalize(_cross(v1, v2), "derived projection normal")
    return v1, v2, normal


# ---------------------------------------------------------------------------
# CATIA document/view helpers
# ---------------------------------------------------------------------------


def _active_drawing(conn: Any) -> Any:
    getter = getattr(conn, "get_active_drawing_document", None)
    if callable(getter):
        return getter()
    app = conn.connect(visible=True)
    doc = app.ActiveDocument
    if "drawing" not in safe_str(_safe_attr(doc, "Type", "")).lower() and not hasattr(doc, "Sheets"):
        raise CATIAError("The active CATIA document is not a CATDrawing")
    return doc


def _active_sheet(drawing_document: Any) -> Any:
    return drawing_document.Sheets.ActiveSheet


def _view_by_name(sheet: Any, view_name: str) -> Any:
    name = _nonempty(view_name, "view_name")
    views = sheet.Views
    try:
        return views.Item(name)
    except Exception:
        pass
    for i in range(1, int(views.Count) + 1):
        view = views.Item(i)
        if safe_str(_safe_attr(view, "Name", "")).casefold() == name.casefold():
            return view
    raise ValueError(f"Drawing view not found: {name}")


def _unique_view_name(sheet: Any, requested: str) -> str:
    base = _nonempty(requested, "view_name")
    existing = {
        safe_str(_safe_attr(sheet.Views.Item(i), "Name", "")).casefold()
        for i in range(1, int(sheet.Views.Count) + 1)
    }
    if base.casefold() not in existing:
        return base
    for suffix in range(2, 10000):
        candidate = f"{base}_{suffix}"
        if candidate.casefold() not in existing:
            return candidate
    raise RuntimeError("Could not allocate a unique drawing-view name")


def _normalize_model_path(model_path: Any) -> str:
    raw = _nonempty(model_path, "model_path")
    normalized = normalize_path(raw)
    path = Path(normalized)
    if not path.exists() or not path.is_file():
        raise CATIAError(f"Model file does not exist: {normalized}")
    if path.suffix.lower() not in {".catpart", ".catproduct"}:
        raise ValueError("model_path must point to a .CATPart or .CATProduct")
    return str(path.resolve())


def _path_key(path: str) -> str:
    return os.path.normcase(os.path.abspath(path))


def _find_open_document(application: Any, full_path: str) -> Any | None:
    docs = application.Documents
    target = _path_key(full_path)
    for i in range(1, int(docs.Count) + 1):
        doc = docs.Item(i)
        current = safe_str(_safe_attr(doc, "FullName", ""))
        if current and _path_key(current) == target:
            return doc
    return None


def _represented_3d_object(model_document: Any) -> Any:
    # Match the repository's drafting.py behavior: Part first, Product second.
    try:
        return model_document.Part
    except Exception:
        pass
    try:
        return model_document.Product
    except Exception:
        pass
    return model_document


def _update_view(view: Any, sheet: Any, drawing_document: Any) -> tuple[list[str], bool]:
    warnings: list[str] = []
    updated = False
    behavior = _safe_attr(view, "GenerativeBehavior")
    for target_name, target, methods in (
        ("generative_behavior", behavior, ("ForceUpdate", "Update")),
        ("sheet", sheet, ("ForceUpdate", "Update")),
        ("drawing_document", drawing_document, ("Update",)),
    ):
        if target is None:
            continue
        success = False
        errors: list[str] = []
        for method_name in methods:
            try:
                getattr(target, method_name)()
                success = True
                updated = True
                break
            except Exception as exc:
                errors.append(f"{method_name}: {_format_error(exc)}")
        if not success and errors:
            warnings.append(f"Could not update {target_name}: {errors}")
    try:
        view.SaveEdition()
    except Exception:
        pass
    return warnings, updated


def _view_size(view: Any) -> Optional[list[float]]:
    # pywin32 commonly returns a tuple for Size()/GetSize-like dispatch calls.
    for member in ("Size", "GetSize"):
        try:
            candidate = getattr(view, member)
            value = candidate() if callable(candidate) else candidate
            if isinstance(value, (tuple, list)) and len(value) >= 4:
                vals = [float(value[i]) for i in range(4)]
                if all(math.isfinite(v) for v in vals):
                    return vals
        except Exception:
            continue
    return None


def _view_summary(view: Any) -> dict[str, Any]:
    result: dict[str, Any] = {
        "name": safe_str(_safe_attr(view, "Name", "")),
        "is_generative": None,
        "view_type": _safe_attr(view, "ViewType"),
        "x": _safe_attr(view, "x", _safe_attr(view, "xAxisData")),
        "y": _safe_attr(view, "y", _safe_attr(view, "yAxisData")),
        "scale": _safe_attr(view, "Scale"),
        "size": _view_size(view),
        "geometric_element_count": _safe_count(_safe_attr(view, "GeometricElements")),
    }
    try:
        result["is_generative"] = bool(view.IsGenerative())
    except Exception:
        try:
            result["is_generative"] = bool(view.IsGenerative)
        except Exception:
            pass
    return result


def _remove_view(sheet: Any, view: Any) -> bool:
    name = safe_str(_safe_attr(view, "Name", ""))
    views = sheet.Views
    try:
        if name:
            views.Remove(name)
        else:
            # fallback by identity/index
            for i in range(int(views.Count), 0, -1):
                if views.Item(i) == view:
                    views.Remove(i)
                    break
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Drawing geometry helpers for datum + analyzer
# ---------------------------------------------------------------------------


def _automation_type(obj: Any) -> str:
    for attr in ("TypeName", "AutomationType", "Type"):
        value = _safe_attr(obj, attr)
        if value is not None:
            text = safe_str(value)
            if text:
                return text
    return obj.__class__.__name__


def _geometry_by_selector(view: Any, selector: int | str) -> tuple[Any, int, str]:
    elements = view.GeometricElements
    if isinstance(selector, bool):
        raise ValueError("attach_element must be a 1-based index or exact element name")
    if isinstance(selector, int):
        if selector < 1 or selector > int(elements.Count):
            raise ValueError(
                f"attach_element index {selector} is outside 1..{int(elements.Count)}"
            )
        obj = elements.Item(selector)
        return obj, selector, safe_str(_safe_attr(obj, "Name", f"#{selector}"))

    name = _nonempty(selector, "attach_element")
    try:
        obj = elements.Item(name)
        # determine index best effort
        for i in range(1, int(elements.Count) + 1):
            try:
                if elements.Item(i) == obj:
                    return obj, i, safe_str(_safe_attr(obj, "Name", name))
            except Exception:
                continue
        return obj, -1, safe_str(_safe_attr(obj, "Name", name))
    except Exception:
        pass
    for i in range(1, int(elements.Count) + 1):
        obj = elements.Item(i)
        obj_name = safe_str(_safe_attr(obj, "Name", ""))
        if obj_name.casefold() == name.casefold():
            return obj, i, obj_name
    raise ValueError(f"Drawing geometry not found: {name}")


def _coerce_numeric_sequence(value: Any, min_len: int = 2) -> Optional[list[float]]:
    if not isinstance(value, (tuple, list)):
        return None
    try:
        vals = [float(x) for x in value]
    except Exception:
        return None
    if len(vals) < min_len or not all(math.isfinite(x) for x in vals):
        return None
    return vals


def _try_call_sequence(obj: Any, method_names: Iterable[str], min_len: int = 2) -> Optional[list[float]]:
    for name in method_names:
        try:
            method = getattr(obj, name)
        except Exception:
            continue
        if not callable(method):
            continue
        try:
            vals = _coerce_numeric_sequence(method(), min_len=min_len)
            if vals is not None:
                return vals
        except Exception:
            continue
    return None


def _geometry_center(obj: Any) -> Optional[tuple[float, float]]:
    vals = _try_call_sequence(obj, ("GetCenter", "GetCenterPoint"), min_len=2)
    if vals is not None:
        return (vals[0], vals[1])
    center = _safe_attr(obj, "CenterPoint")
    if center is not None:
        coords = _try_call_sequence(center, ("GetCoordinates", "GetCoord"), min_len=2)
        if coords is not None:
            return (coords[0], coords[1])
        x = _safe_attr(center, "x", _safe_attr(center, "X"))
        y = _safe_attr(center, "y", _safe_attr(center, "Y"))
        if x is not None and y is not None:
            try:
                return (float(x), float(y))
            except Exception:
                pass
    return None


def _geometry_origin(obj: Any) -> Optional[tuple[float, float]]:
    vals = _try_call_sequence(obj, ("GetOrigin",), min_len=2)
    if vals is not None:
        return (vals[0], vals[1])
    return None


def _geometry_direction(obj: Any) -> Optional[tuple[float, float]]:
    vals = _try_call_sequence(obj, ("GetDirection",), min_len=2)
    if vals is not None:
        x, y = vals[0], vals[1]
        length = math.hypot(x, y)
        if length > _EPS:
            return (x / length, y / length)
    return None


def _geometry_radius(obj: Any) -> Optional[float]:
    for name in ("Radius", "radius"):
        value = _safe_attr(obj, name)
        if value is not None:
            try:
                radius = abs(float(value))
                if math.isfinite(radius) and radius > _EPS:
                    return radius
            except Exception:
                pass
    vals = _try_call_sequence(obj, ("GetRadius",), min_len=1)
    if vals:
        radius = abs(vals[0])
        if radius > _EPS:
            return radius
    return None


def _geometry_range_box(obj: Any) -> Optional[list[float]]:
    vals = _try_call_sequence(obj, ("GetRangeBox", "GetBoundingBox"), min_len=4)
    if vals is not None and len(vals) >= 4:
        x1, y1, x2, y2 = vals[:4]
        return [min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)]
    center = _geometry_center(obj)
    radius = _geometry_radius(obj)
    if center is not None and radius is not None:
        return [
            center[0] - radius,
            center[1] - radius,
            center[0] + radius,
            center[1] + radius,
        ]
    return None


def _geometry_anchor(obj: Any) -> Optional[tuple[float, float]]:
    center = _geometry_center(obj)
    if center is not None:
        radius = _geometry_radius(obj)
        if radius is not None:
            # Anchor on circumference instead of center for a circular feature.
            return (center[0] + radius, center[1])
        return center
    origin = _geometry_origin(obj)
    if origin is not None:
        return origin
    box = _geometry_range_box(obj)
    if box is not None:
        return ((box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0)
    return None


def _describe_geometry(obj: Any, index: int) -> dict[str, Any]:
    obj_type = _automation_type(obj)
    center = _geometry_center(obj)
    origin = _geometry_origin(obj)
    direction = _geometry_direction(obj)
    radius = _geometry_radius(obj)
    bbox = _geometry_range_box(obj)
    name = safe_str(_safe_attr(obj, "Name", ""))

    lower_type = obj_type.lower()
    shape_class = "other"
    if "circle" in lower_type:
        shape_class = "circle"
    elif "line" in lower_type:
        shape_class = "line"
    elif "point" in lower_type:
        shape_class = "point"
    elif "curve" in lower_type or "arc" in lower_type:
        shape_class = "curve"
    elif center is not None and radius is not None:
        shape_class = "circle_like"
    elif direction is not None:
        shape_class = "line_like"

    record: dict[str, Any] = {
        "selector": index,
        "name": name,
        "automation_type": obj_type,
        "shape_class": shape_class,
        "center": list(center) if center is not None else None,
        "origin": list(origin) if origin is not None else None,
        "direction": list(direction) if direction is not None else None,
        "radius": radius,
        "range_box": bbox,
    }
    if bbox is not None:
        record["bbox_width"] = bbox[2] - bbox[0]
        record["bbox_height"] = bbox[3] - bbox[1]
    return record


def _is_helper_or_axis(record: dict[str, Any]) -> bool:
    text = f"{record.get('name','')} {record.get('automation_type','')}".casefold()
    return any(token in text for token in ("mcp_helper", "helper", "axis", "centerline"))


def _distance2(a: Sequence[float], b: Sequence[float]) -> float:
    return math.hypot(float(a[0]) - float(b[0]), float(a[1]) - float(b[1]))


def _cluster_concentric_circles(
    circles: list[dict[str, Any]], center_tolerance_mm: float
) -> list[dict[str, Any]]:
    groups: list[dict[str, Any]] = []
    for circle in sorted(circles, key=lambda item: (item.get("center") or [0, 0])[1]):
        center = circle.get("center")
        if center is None:
            continue
        matched = None
        for group in groups:
            if _distance2(center, group["center"]) <= center_tolerance_mm:
                matched = group
                break
        if matched is None:
            groups.append({"center": list(center), "members": [circle]})
        else:
            matched["members"].append(circle)
            # stable running mean center
            n = len(matched["members"])
            matched["center"][0] = (
                matched["center"][0] * (n - 1) + center[0]
            ) / n
            matched["center"][1] = (
                matched["center"][1] * (n - 1) + center[1]
            ) / n

    result: list[dict[str, Any]] = []
    for idx, group in enumerate(groups, 1):
        members = sorted(group["members"], key=lambda item: item.get("radius") or 0.0)
        result.append(
            {
                "feature_group_id": f"CIRCULAR_FEATURE_{idx}",
                "center": group["center"],
                "radii": [item.get("radius") for item in members],
                "selectors": [item.get("selector") for item in members],
                "names": [item.get("name") for item in members],
                "concentric_contour_count": len(members),
                "semantic_classification": "hole_or_boss_or_recess_unknown",
                "semantic_confidence": "low",
                "reason": (
                    "2D projected concentric contours are detected, but projected "
                    "geometry alone cannot prove material removal versus protrusion."
                ),
            }
        )
    return result


def _cluster_equal_radius_patterns(
    circles: list[dict[str, Any]], radius_tolerance_mm: float
) -> list[dict[str, Any]]:
    usable = [c for c in circles if c.get("radius") is not None and c.get("center") is not None]
    used: set[int] = set()
    patterns: list[dict[str, Any]] = []
    for i, circle in enumerate(usable):
        if i in used:
            continue
        radius = float(circle["radius"])
        group = [circle]
        used.add(i)
        for j in range(i + 1, len(usable)):
            if j in used:
                continue
            other = usable[j]
            if abs(float(other["radius"]) - radius) <= radius_tolerance_mm:
                group.append(other)
                used.add(j)
        if len(group) < 2:
            continue
        centers = [item["center"] for item in group]
        xs = sorted(float(c[0]) for c in centers)
        ys = sorted(float(c[1]) for c in centers)
        patterns.append(
            {
                "pattern_id": f"EQUAL_RADIUS_{len(patterns)+1}",
                "count": len(group),
                "nominal_radius": sum(float(item["radius"]) for item in group) / len(group),
                "selectors": [item["selector"] for item in group],
                "centers": centers,
                "x_span": xs[-1] - xs[0] if xs else 0.0,
                "y_span": ys[-1] - ys[0] if ys else 0.0,
                "pattern_semantics": "repeated_equal_radius_projected_contours",
                "semantic_confidence": "medium",
            }
        )
    patterns.sort(key=lambda p: (-p["count"], p["nominal_radius"]))
    return patterns


def _classify_line_orientation(record: dict[str, Any], angular_tolerance_deg: float) -> str:
    direction = record.get("direction")
    if direction is None:
        return "unknown"
    dx, dy = abs(float(direction[0])), abs(float(direction[1]))
    tol = math.sin(math.radians(max(0.0, min(45.0, angular_tolerance_deg))))
    if dy <= tol:
        return "horizontal"
    if dx <= tol:
        return "vertical"
    return "oblique"


def _candidate_outer_edges(
    lines: list[dict[str, Any]], view_bbox: Optional[list[float]]
) -> list[dict[str, Any]]:
    if not lines:
        return []
    scored: list[tuple[float, dict[str, Any]]] = []
    for line in lines:
        box = line.get("range_box")
        if box is None:
            continue
        length_proxy = max(float(line.get("bbox_width") or 0.0), float(line.get("bbox_height") or 0.0))
        score = length_proxy
        if view_bbox is not None:
            vx1, vy1, vx2, vy2 = view_bbox
            proximity = min(
                abs(box[0] - vx1), abs(box[2] - vx2), abs(box[1] - vy1), abs(box[3] - vy2)
            )
            score += max(0.0, 20.0 - proximity)
        copy = dict(line)
        copy["outer_edge_score"] = score
        scored.append((score, copy))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [item[1] for item in scored[: min(12, len(scored))]]


# ---------------------------------------------------------------------------
# MCP registration
# ---------------------------------------------------------------------------


def register_tools(mcp: Any, ctx: Any) -> list[str]:
    """Register four advanced drawing tools and return their MCP names."""

    conn = ctx.conn
    names: list[str] = []

    @mcp.tool()
    def catia_create_front_view_by_direction(
        model_path: str,
        view_name: str,
        origin_x: float,
        origin_y: float,
        scale: float,
        sight_direction_xyz: list[float],
        up_direction_xyz: list[float],
        replace_existing: bool = False,
        close_model_if_opened_by_tool: bool = False,
    ) -> dict[str, Any]:
        """Create a true generative CATIA Front drawing view from arbitrary direction.

        sight_direction_xyz is the requested projection-plane normal in the 3D
        model axis system. up_direction_xyz controls the view's vertical direction.
        The tool orthogonalizes these vectors and passes two in-plane vectors to
        DrawingViewGenerativeBehavior.DefineFrontView. This removes the fixed-view
        limitation of the original three-view helper.

        The active document must be a CATDrawing. Coordinates are sheet millimetres.
        """
        warnings: list[str] = []
        created_view = None
        model_document = None
        model_opened_by_tool = False
        try:
            application = conn.connect(visible=True)
            drawing_document = _active_drawing(conn)
            sheet = _active_sheet(drawing_document)
            normalized_model_path = _normalize_model_path(model_path)
            x = _finite(origin_x, "origin_x")
            y = _finite(origin_y, "origin_y")
            view_scale = _positive(scale, "scale")
            v1, v2, normal = _projection_plane_vectors(
                sight_direction_xyz, up_direction_xyz
            )

            requested_name = _nonempty(view_name, "view_name")
            if replace_existing:
                try:
                    old_view = _view_by_name(sheet, requested_name)
                    if not _remove_view(sheet, old_view):
                        raise RuntimeError(f"Could not remove existing view '{requested_name}'")
                except ValueError:
                    pass
                final_name = requested_name
            else:
                final_name = _unique_view_name(sheet, requested_name)

            model_document = _find_open_document(application, normalized_model_path)
            if model_document is None:
                model_document = application.Documents.Open(normalized_model_path)
                model_opened_by_tool = True

            views = sheet.Views
            count_before = int(views.Count)
            created_view = views.Add(final_name)
            behavior = created_view.GenerativeBehavior
            behavior.Document = _represented_3d_object(model_document)
            behavior.DefineFrontView(
                v1[0], v1[1], v1[2],
                v2[0], v2[1], v2[2],
            )
            created_view.x = x
            created_view.y = y
            created_view.Scale = view_scale

            update_warnings, _ = _update_view(created_view, sheet, drawing_document)
            warnings.extend(update_warnings)
            count_after = int(views.Count)
            summary = _view_summary(created_view)
            if count_after != count_before + 1:
                raise RuntimeError(
                    f"Drawing view count changed {count_before}->{count_after}; expected +1"
                )
            if summary.get("is_generative") is False:
                raise RuntimeError("CATIA created the view but it is not generative")
            if summary.get("geometric_element_count") == 0:
                warnings.append(
                    "The view exists but DrawingView.GeometricElements is empty; some CATIA "
                    "releases do not expose generated contours through this collection."
                )

            data = {
                "operation": "catia_create_front_view_by_direction",
                "drawing_view": summary,
                "view_count_before": count_before,
                "view_count_after": count_after,
                "model_path": normalized_model_path,
                "model_opened_by_tool": model_opened_by_tool,
                "requested_sight_direction_xyz": list(_vec3(sight_direction_xyz, "sight_direction_xyz")),
                "requested_up_direction_xyz": list(_vec3(up_direction_xyz, "up_direction_xyz")),
                "catia_projection_plane_v1": list(v1),
                "catia_projection_plane_v2": list(v2),
                "verified_projection_normal": list(normal),
                "projection_normal_definition": "cross(V1,V2)",
                "native_generative_front_view_created": True,
                "document_save_required": True,
            }

            if model_opened_by_tool and close_model_if_opened_by_tool:
                try:
                    model_document.Close()
                    data["model_closed_by_tool"] = True
                except Exception as exc:
                    warnings.append(f"Could not close source model: {_format_error(exc)}")
                    data["model_closed_by_tool"] = False
            else:
                data["model_closed_by_tool"] = False
            return _success(data, warnings)
        except Exception as exc:
            cleanup = None
            if created_view is not None:
                try:
                    drawing_document = _active_drawing(conn)
                    cleanup = _remove_view(_active_sheet(drawing_document), created_view)
                except Exception:
                    cleanup = False
            return _error(
                exc,
                data={
                    "operation": "catia_create_front_view_by_direction",
                    "created_view_cleanup_attempted": created_view is not None,
                    "created_view_cleanup_succeeded": cleanup,
                    "model_opened_by_tool": model_opened_by_tool,
                },
                warnings=warnings,
            )

    names.append("catia_create_front_view_by_direction")

    @mcp.tool()
    def catia_create_isometric_drawing_view(
        model_path: str,
        view_name: str,
        x: float,
        y: float,
        scale: float,
        orientation: str = "isometric",
        sight_direction_xyz: list[float] | None = None,
        up_direction_xyz: list[float] | None = None,
        replace_existing: bool = False,
        close_model_if_opened_by_tool: bool = False,
    ) -> dict[str, Any]:
        """Create a true generative isometric DrawingView in the active CATDrawing.

        This calls DrawingViewGenerativeBehavior.DefineIsometricView; it is not a
        3D viewer camera command. orientation supports isometric/NE, NW, SE, SW.
        For deterministic custom orientation, provide both sight_direction_xyz and
        up_direction_xyz; these override the preset.
        """
        warnings: list[str] = []
        created_view = None
        model_document = None
        model_opened_by_tool = False
        try:
            application = conn.connect(visible=True)
            drawing_document = _active_drawing(conn)
            sheet = _active_sheet(drawing_document)
            normalized_model_path = _normalize_model_path(model_path)
            px = _finite(x, "x")
            py = _finite(y, "y")
            view_scale = _positive(scale, "scale")

            if (sight_direction_xyz is None) ^ (up_direction_xyz is None):
                raise ValueError(
                    "sight_direction_xyz and up_direction_xyz must be supplied together"
                )

            if sight_direction_xyz is not None and up_direction_xyz is not None:
                v1, v2, normal = _projection_plane_vectors(
                    sight_direction_xyz, up_direction_xyz
                )
                orientation_used = "custom"
            else:
                key = _nonempty(orientation, "orientation").strip().lower()
                # True equal-axis isometric basis used by common CATIA macros:
                # V1=(-1/sqrt2, +1/sqrt2, 0)
                # V2=(-1/sqrt6, -1/sqrt6, +2/sqrt6)
                s2 = 1.0 / math.sqrt(2.0)
                s6 = 1.0 / math.sqrt(6.0)
                presets = {
                    "isometric": ((-s2, s2, 0.0), (-s6, -s6, 2.0 * s6)),
                    "ne": ((-s2, s2, 0.0), (-s6, -s6, 2.0 * s6)),
                    "nw": ((s2, s2, 0.0), (s6, -s6, 2.0 * s6)),
                    "se": ((-s2, -s2, 0.0), (-s6, s6, 2.0 * s6)),
                    "sw": ((s2, -s2, 0.0), (s6, s6, 2.0 * s6)),
                }
                if key not in presets:
                    raise ValueError("orientation must be one of: isometric, NE, NW, SE, SW")
                v1, v2 = presets[key]
                normal = _normalize(_cross(v1, v2), "preset projection normal")
                orientation_used = key

            requested_name = _nonempty(view_name, "view_name")
            if replace_existing:
                try:
                    old_view = _view_by_name(sheet, requested_name)
                    if not _remove_view(sheet, old_view):
                        raise RuntimeError(f"Could not remove existing view '{requested_name}'")
                except ValueError:
                    pass
                final_name = requested_name
            else:
                final_name = _unique_view_name(sheet, requested_name)

            model_document = _find_open_document(application, normalized_model_path)
            if model_document is None:
                model_document = application.Documents.Open(normalized_model_path)
                model_opened_by_tool = True

            views = sheet.Views
            count_before = int(views.Count)
            created_view = views.Add(final_name)
            behavior = created_view.GenerativeBehavior
            behavior.Document = _represented_3d_object(model_document)
            behavior.DefineIsometricView(
                v1[0], v1[1], v1[2],
                v2[0], v2[1], v2[2],
            )
            created_view.x = px
            created_view.y = py
            created_view.Scale = view_scale
            update_warnings, _ = _update_view(created_view, sheet, drawing_document)
            warnings.extend(update_warnings)

            count_after = int(views.Count)
            summary = _view_summary(created_view)
            if count_after != count_before + 1:
                raise RuntimeError(
                    f"Drawing view count changed {count_before}->{count_after}; expected +1"
                )
            if summary.get("is_generative") is False:
                raise RuntimeError("CATIA created the isometric view but it is not generative")

            data = {
                "operation": "catia_create_isometric_drawing_view",
                "drawing_view": summary,
                "orientation": orientation_used,
                "catia_projection_plane_v1": list(v1),
                "catia_projection_plane_v2": list(v2),
                "verified_projection_normal": list(normal),
                "model_path": normalized_model_path,
                "model_opened_by_tool": model_opened_by_tool,
                "native_generative_isometric_view_created": True,
                "document_save_required": True,
            }
            if model_opened_by_tool and close_model_if_opened_by_tool:
                try:
                    model_document.Close()
                    data["model_closed_by_tool"] = True
                except Exception as exc:
                    warnings.append(f"Could not close source model: {_format_error(exc)}")
                    data["model_closed_by_tool"] = False
            else:
                data["model_closed_by_tool"] = False
            return _success(data, warnings)
        except Exception as exc:
            cleanup = None
            if created_view is not None:
                try:
                    drawing_document = _active_drawing(conn)
                    cleanup = _remove_view(_active_sheet(drawing_document), created_view)
                except Exception:
                    cleanup = False
            return _error(
                exc,
                data={
                    "operation": "catia_create_isometric_drawing_view",
                    "created_view_cleanup_attempted": created_view is not None,
                    "created_view_cleanup_succeeded": cleanup,
                    "model_opened_by_tool": model_opened_by_tool,
                },
                warnings=warnings,
            )

    names.append("catia_create_isometric_drawing_view")

    @mcp.tool()
    def catia_create_datum_feature(
        view_name: str,
        datum_name: str,
        attach_element: int | str,
        position_xy: list[float],
        leader_xy: list[float] | None = None,
        font_size: float = 3.5,
        require_geometry_attachment: bool = True,
    ) -> dict[str, Any]:
        """Create a native associative datum-feature *drawing representation*.

        The tool creates a rectangular-framed DrawingText (A/B/C...), adds a native
        DrawingLeader, sets the text AssociativeElement and the leader HeadTarget to
        a real DrawingView.GeometricElement, then verifies the association.

        CATIA V5's documented classic Drafting Automation API does not expose a
        semantic Datum Feature creation object/method. Consequently this tool reports
        semantic_datum_feature_created=False. It is suitable for a production drawing
        visual datum indicator, but callers needing semantic FTA/PMI datum objects must
        use another API layer.

        position_xy and leader_xy are in the target DrawingView coordinate system.
        """
        warnings: list[str] = []
        text_obj = None
        text_index = None
        try:
            _ = conn.connect(visible=True)
            drawing_document = _active_drawing(conn)
            sheet = _active_sheet(drawing_document)
            view = _view_by_name(sheet, view_name)
            view.Activate()

            datum = _nonempty(datum_name, "datum_name").upper()
            if len(datum) > 8 or any(ch.isspace() or ch == "|" for ch in datum):
                raise ValueError("datum_name must be a short datum identifier without whitespace or '|'")
            pos = _point2(position_xy, "position_xy")
            fs = _positive(font_size, "font_size")
            element, element_index, element_name = _geometry_by_selector(view, attach_element)

            if leader_xy is None:
                anchor = _geometry_anchor(element)
                if anchor is None:
                    raise RuntimeError(
                        "Could not derive a leader anchor from attach_element; provide leader_xy explicitly"
                    )
                leader = anchor
                leader_source = "derived_from_attach_element_geometry"
            else:
                leader = _point2(leader_xy, "leader_xy")
                leader_source = "caller_supplied"

            texts = view.Texts
            before = int(texts.Count)
            text_obj = texts.Add(datum, pos[0], pos[1])
            text_index = int(texts.Count)
            try:
                text_obj.SetFontSize(0, 0, fs)
            except Exception:
                props = _safe_attr(text_obj, "TextProperties")
                if props is not None:
                    try:
                        props.FontSize = fs
                    except Exception as exc:
                        warnings.append(f"Could not set datum font size: {_format_error(exc)}")

            # Resolve the CATIA enum from the repository connection when available.
            # CatTextFrameType normally starts catNone=0, catRectangle=1.
            constants = _safe_attr(ctx.conn, "constants", None)
            try:
                CAT_RECTANGLE = int(getattr(constants, "catRectangle"))
            except Exception:
                CAT_RECTANGLE = 1
            frame_applied = False
            try:
                text_obj.ActivateFrame(CAT_RECTANGLE)
                frame_applied = True
            except Exception:
                try:
                    text_obj.FrameType = CAT_RECTANGLE
                    frame_applied = True
                except Exception as exc:
                    warnings.append(f"Could not apply rectangular datum frame: {_format_error(exc)}")

            associative_element_set = False
            try:
                text_obj.AssociativeElement = element
                associative_element_set = True
            except Exception as exc:
                warnings.append(f"DrawingText.AssociativeElement could not be set: {_format_error(exc)}")

            leaders = text_obj.Leaders
            leader_obj = leaders.Add(leader[0], leader[1])
            head_target_attached = False
            try:
                leader_obj.HeadTarget = element
                # Readback is stronger than assuming setter success.
                readback = leader_obj.HeadTarget
                head_target_attached = readback is not None
            except Exception as exc:
                warnings.append(f"DrawingLeader.HeadTarget could not be attached/read back: {_format_error(exc)}")

            try:
                view.SaveEdition()
            except Exception:
                pass
            update_warnings, _ = _update_view(view, sheet, drawing_document)
            warnings.extend(update_warnings)

            after = int(texts.Count)
            leader_count = _safe_count(text_obj.Leaders)
            verified = bool(
                after == before + 1
                and leader_count is not None
                and leader_count >= 1
                and (head_target_attached or associative_element_set)
            )
            if require_geometry_attachment and not head_target_attached:
                raise RuntimeError(
                    "Datum leader was created but HeadTarget attachment to the requested geometry was not verified"
                )
            if not verified:
                raise RuntimeError("Datum drawing representation failed post-creation verification")

            return _success(
                {
                    "operation": "catia_create_datum_feature",
                    "view_name": safe_str(_safe_attr(view, "Name", view_name)),
                    "datum_name": datum,
                    "drawing_text_index": text_index,
                    "drawing_text_name": safe_str(_safe_attr(text_obj, "Name", "")),
                    "position_mm_view": list(pos),
                    "leader_head_mm_view": list(leader),
                    "leader_position_source": leader_source,
                    "attach_element_selector": attach_element,
                    "attach_element_index": element_index,
                    "attach_element_name": element_name,
                    "attach_element_type": _automation_type(element),
                    "rectangular_frame_applied": frame_applied,
                    "associative_element_set": associative_element_set,
                    "leader_count": leader_count,
                    "head_target_attached": head_target_attached,
                    "native_drafting_objects_created": ["DrawingText", "DrawingLeader"],
                    "semantic_datum_feature_created": False,
                    "semantic_limitation": (
                        "Classic CATIA V5 Drafting Automation does not expose a documented semantic "
                        "Datum Feature creation API. This is an associative native drawing representation."
                    ),
                    "model_modified": True,
                    "document_save_required": True,
                },
                warnings,
            )
        except Exception as exc:
            cleanup = {"attempted": False, "succeeded": None}
            if text_obj is not None:
                cleanup["attempted"] = True
                try:
                    drawing_document = _active_drawing(conn)
                    view = _view_by_name(_active_sheet(drawing_document), view_name)
                    texts = view.Texts
                    removed = False
                    if text_index is not None and text_index <= int(texts.Count):
                        try:
                            texts.Remove(text_index)
                            removed = True
                        except Exception:
                            pass
                    if not removed:
                        obj_name = safe_str(_safe_attr(text_obj, "Name", ""))
                        if obj_name:
                            try:
                                texts.Remove(obj_name)
                                removed = True
                            except Exception:
                                pass
                    cleanup["succeeded"] = removed
                except Exception:
                    cleanup["succeeded"] = False
            return _error(
                exc,
                data={
                    "operation": "catia_create_datum_feature",
                    "cleanup": cleanup,
                    "semantic_datum_feature_created": False,
                },
                warnings=warnings,
            )

    names.append("catia_create_datum_feature")

    @mcp.tool()
    def catia_analyze_drawing_features(
        view_name: str,
        max_items: int = 1000,
        center_tolerance_mm: float = 0.20,
        radius_tolerance_mm: float = 0.05,
        angular_tolerance_deg: float = 2.0,
    ) -> dict[str, Any]:
        """Analyze projected 2D geometry and return engineering-oriented candidates.

        This is a conservative semantic layer above DrawingView.GeometricElements.
        It inventories circles/lines, clusters concentric circular features, detects
        repeated equal-radius patterns, identifies long/boundary-like outer-edge
        candidates, and separates horizontal/vertical/oblique line candidates.

        Important: 2D projected contours cannot reliably prove "hole" vs "boss" or
        functional design intent. The tool therefore returns conservative semantic
        labels and confidence instead of fabricating 3D meaning.
        """
        warnings: list[str] = []
        try:
            _ = conn.connect(visible=True)
            drawing_document = _active_drawing(conn)
            sheet = _active_sheet(drawing_document)
            view = _view_by_name(sheet, view_name)
            elements = view.GeometricElements
            count = int(elements.Count)
            limit = max(1, min(int(max_items), count if count > 0 else 1))
            center_tol = _positive(center_tolerance_mm, "center_tolerance_mm")
            radius_tol = _positive(radius_tolerance_mm, "radius_tolerance_mm")
            angle_tol = _positive(angular_tolerance_deg, "angular_tolerance_deg")

            geometry: list[dict[str, Any]] = []
            failures: list[dict[str, Any]] = []
            excluded: list[dict[str, Any]] = []
            for i in range(1, min(limit, count) + 1):
                try:
                    record = _describe_geometry(elements.Item(i), i)
                    if _is_helper_or_axis(record):
                        excluded.append(record)
                    else:
                        geometry.append(record)
                except Exception as exc:
                    failures.append({"selector": i, "error": _format_error(exc)})

            circles = [
                item for item in geometry
                if item.get("shape_class") in {"circle", "circle_like"}
                and item.get("center") is not None
                and item.get("radius") is not None
            ]
            lines = [
                item for item in geometry
                if item.get("shape_class") in {"line", "line_like"}
                and item.get("direction") is not None
            ]

            horizontal: list[dict[str, Any]] = []
            vertical: list[dict[str, Any]] = []
            oblique: list[dict[str, Any]] = []
            unknown_lines: list[dict[str, Any]] = []
            for line in lines:
                orientation = _classify_line_orientation(line, angle_tol)
                enriched = dict(line)
                enriched["orientation"] = orientation
                if orientation == "horizontal":
                    horizontal.append(enriched)
                elif orientation == "vertical":
                    vertical.append(enriched)
                elif orientation == "oblique":
                    oblique.append(enriched)
                else:
                    unknown_lines.append(enriched)

            view_size = _view_size(view)
            # Existing drafting.py treats Size as drawing-view bbox. Preserve it
            # without assuming undocumented element-coordinate transforms.
            outer_candidates = _candidate_outer_edges(lines, view_size)
            circular_features = _cluster_concentric_circles(circles, center_tol)
            patterns = _cluster_equal_radius_patterns(circles, radius_tol)

            # Conservative dimensional candidates useful to Codex.
            dimension_candidates: list[dict[str, Any]] = []
            for circle in circles:
                dimension_candidates.append(
                    {
                        "kind": "diameter",
                        "element1": circle["selector"],
                        "feature_center": circle["center"],
                        "nominal_radius": circle["radius"],
                        "reason": "native circular projected geometry",
                        "confidence": "high",
                    }
                )
            for feature in circular_features:
                dimension_candidates.append(
                    {
                        "kind": "feature_location_xy",
                        "feature_group_id": feature["feature_group_id"],
                        "center": feature["center"],
                        "recommended_native_tools": ["center_to_line", "center_to_center"],
                        "reason": "major circular feature center requires manufacturing location definition",
                        "confidence": "medium",
                    }
                )

            if failures:
                warnings.append(f"{len(failures)} geometry element(s) could not be described")
            if not circles:
                warnings.append("No circle-like projected geometry was exposed in this view")
            if not lines:
                warnings.append("No line-like projected geometry was exposed in this view")

            return _success(
                {
                    "operation": "catia_analyze_drawing_features",
                    "view": _view_summary(view),
                    "geometry_count": count,
                    "returned_geometry_count": len(geometry),
                    "truncated": count > limit,
                    "excluded_helper_or_axis_geometry": excluded,
                    "description_failures": failures,
                    "circles": circles,
                    "horizontal_lines": horizontal,
                    "vertical_lines": vertical,
                    "oblique_lines": oblique,
                    "unknown_lines": unknown_lines,
                    "candidate_outer_edges": outer_candidates,
                    "candidate_hole_or_boss_features": circular_features,
                    "candidate_holes": [],
                    "candidate_bosses": [],
                    "hole_boss_classification_policy": (
                        "Conservative: 2D projected contours alone do not prove hole vs boss. "
                        "Use 3D topology/PMI or a known reference drawing before assigning semantics."
                    ),
                    "patterns": patterns,
                    "dimension_candidates": dimension_candidates,
                    "analysis_tolerances": {
                        "center_tolerance_mm": center_tol,
                        "radius_tolerance_mm": radius_tol,
                        "angular_tolerance_deg": angle_tol,
                    },
                    "geometry_selector_stability_warning": (
                        "Selectors are 1-based DrawingView.GeometricElements indices and must be "
                        "re-queried after view regeneration/ForceUpdate."
                    ),
                    "model_modified": False,
                    "document_save_required": False,
                },
                warnings,
            )
        except Exception as exc:
            return _error(exc, data={"operation": "catia_analyze_drawing_features"})

    names.append("catia_analyze_drawing_features")

    return names
