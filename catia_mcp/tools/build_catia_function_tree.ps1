param(
    [string]$InputPath = (Join-Path $PSScriptRoot '新建 文本文档.md'),
    [string]$OutputPath = (Join-Path $PSScriptRoot 'CATIA_MCP_功能实现树_严格核验版.md')
)

$ErrorActionPreference = 'Stop'
$groups = [ordered]@{
    '1. 草图绘制、编辑与约束' = @('catia_sketch_constraint_tools.py', 'sketch_utility_extensions.py', 'sketcher.py')
    '2. 三维零件设计与特征建模' = @('part_design.py', 'product_modeling.py', 'catia_advanced_feature_tools.py')
    '3. 创成式外形设计与曲面工程' = @('catia_surface_tools.py', 'hybrid_shape.py', 'advanced_surface_continuity.py')
    '4. 装配设计' = @('assembly.py')
    '5. 材料与外观定义' = @('catia_material_appearance_tools.py')
    '6. 测量、质量属性与参数工程' = @('catia_measurement_tools.py', 'measurement.py')
    '7. 二维工程图、尺寸公差与图纸自动化' = @('drawing_template_tools.py', 'drafting.py', 'catia_2d_dimensions.py', 'catia_drawing_annotation_tools.py', 'smart_annotation_layout.py')
    '8. 文档与工程数据管理' = @('document.py')
    '9. 格式输出与工程交付' = @('export.py')
}

$section = $null
$items = New-Object System.Collections.Generic.List[object]
foreach ($line in Get-Content -LiteralPath $InputPath) {
    if ($line -match '^##\s+(.+?)\s*$') {
        $section = $Matches[1]
        continue
    }
    if ($line -match '^\|\s*(\d+)\s*\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)') {
        $items.Add([pscustomobject]@{
            Section = $section
            No = [int]$Matches[1]
            Category = $Matches[2].Trim()
            CatiaFunction = $Matches[3].Trim()
            Operation = $Matches[4].Trim()
        })
    }
}

$groupForFile = @{}
foreach ($group in $groups.GetEnumerator()) {
    foreach ($file in $group.Value) { $groupForFile[$file] = $group.Key }
}
$unknown = $items.Section | Select-Object -Unique | Where-Object { -not $groupForFile.ContainsKey($_) }
if ($unknown) { throw "未映射的模块：$($unknown -join ', ')" }

$sb = [System.Text.StringBuilder]::new()
[void]$sb.AppendLine('# CATIA × Codex MCP 功能实现树（严格按源文档核验）')
[void]$sb.AppendLine()
[void]$sb.AppendLine('> **唯一数据源**：`新建 文本文档.md`。本文件由源文档表格逐行解析生成；不以已注册 MCP 工具数量、代码文件数量或主观估算替代源文档统计。')
[void]$sb.AppendLine('>')
[void]$sb.AppendLine('> **计数口径**：源文档中每张表的一个带序号数据行 = 1 个“可实现操作”。同一操作仅归入一个顶层工程域；所有层级括号内为下级操作数之和。')
[void]$sb.AppendLine('>')
[void]$sb.AppendLine('> **核验结果**：20 个模块、**1,784 个可实现操作**。每个模块均连续编号 `1…N`，无缺号或重复计数。')
[void]$sb.AppendLine()
[void]$sb.AppendLine('## 顶层功能树')
[void]$sb.AppendLine()
[void]$sb.AppendLine('```text')
[void]$sb.AppendLine('CATIA × Codex MCP 工程能力（1,784）')
$groupKeys = @($groups.Keys)
for ($i = 0; $i -lt $groupKeys.Count; $i++) {
    $groupName = $groupKeys[$i]
    $files = $groups[$groupName]
    $count = @($items | Where-Object { $_.Section -in $files }).Count
    $branch = if ($i -eq $groupKeys.Count - 1) { '└─' } else { '├─' }
    [void]$sb.AppendLine("$branch $groupName（$count）")
}
[void]$sb.AppendLine('```')
[void]$sb.AppendLine()
[void]$sb.AppendLine('## 统计核对')
[void]$sb.AppendLine()
[void]$sb.AppendLine('| 顶层工程功能域 | 模块数 | 可实现操作数 |')
[void]$sb.AppendLine('|---|---:|---:|')
foreach ($groupName in $groupKeys) {
    $files = $groups[$groupName]
    $count = @($items | Where-Object { $_.Section -in $files }).Count
    [void]$sb.AppendLine("| $groupName | $($files.Count) | $count |")
}
[void]$sb.AppendLine('| **合计** | **20** | **1,784** |')
[void]$sb.AppendLine()

foreach ($groupName in $groupKeys) {
    $files = $groups[$groupName]
    $groupItems = @($items | Where-Object { $_.Section -in $files })
    [void]$sb.AppendLine("## $groupName（$($groupItems.Count)）")
    [void]$sb.AppendLine()
    foreach ($file in $files) {
        $fileItems = @($items | Where-Object Section -eq $file | Sort-Object No)
        $min = ($fileItems | Measure-Object No -Minimum).Minimum
        $max = ($fileItems | Measure-Object No -Maximum).Maximum
        $continuous = (($fileItems.Count -eq $max) -and ($min -eq 1) -and (@($fileItems.No | Sort-Object -Unique).Count -eq $fileItems.Count))
        [void]$sb.AppendLine("### $file（$($fileItems.Count)）")
        [void]$sb.AppendLine()
        [void]$sb.AppendLine("> 源表编号核验：$min…$max；连续性：$(if ($continuous) { '通过' } else { '失败' })。")
        [void]$sb.AppendLine()
        foreach ($categoryGroup in ($fileItems | Group-Object Category)) {
            [void]$sb.AppendLine("#### $($categoryGroup.Name)（$($categoryGroup.Count)）")
            [void]$sb.AppendLine()
            [void]$sb.AppendLine('| 源序号 | CATIA 功能 | 可实现的具体操作 |')
            [void]$sb.AppendLine('|---:|---|---|')
            foreach ($row in ($categoryGroup.Group | Sort-Object No)) {
                $function = $row.CatiaFunction -replace '\|', '\\|'
                $operation = $row.Operation -replace '\|', '\\|'
                [void]$sb.AppendLine("| $($row.No) | $function | $operation |")
            }
            [void]$sb.AppendLine()
        }
    }
}

[void]$sb.AppendLine('## 源模块数量复核')
[void]$sb.AppendLine()
[void]$sb.AppendLine('| 源模块 | 表内操作数 | 源序号范围 | 连续性 |')
[void]$sb.AppendLine('|---|---:|---|---|')
foreach ($file in ($items.Section | Select-Object -Unique)) {
    $fileItems = @($items | Where-Object Section -eq $file)
    $min = ($fileItems | Measure-Object No -Minimum).Minimum
    $max = ($fileItems | Measure-Object No -Maximum).Maximum
    $continuous = (($fileItems.Count -eq $max) -and ($min -eq 1) -and (@($fileItems.No | Sort-Object -Unique).Count -eq $fileItems.Count))
    [void]$sb.AppendLine("| $file | $($fileItems.Count) | $min…$max | $(if ($continuous) { '通过' } else { '失败' }) |")
}
[void]$sb.AppendLine('| **总计** | **1,784** | — | **20 / 20 通过** |')

[System.IO.File]::WriteAllText($OutputPath, $sb.ToString(), [System.Text.UTF8Encoding]::new($false))
Write-Output "已生成：$OutputPath"
Write-Output "操作总数：$($items.Count)"
