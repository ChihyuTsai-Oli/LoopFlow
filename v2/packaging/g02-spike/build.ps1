# G02 yak: register official commands and pack the product LoopFlow.rui.
# Delete the RhinoCode-generated RUI first; that file is not the product toolbar.
$ErrorActionPreference = "Stop"
$Spike = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoWip = Split-Path -Parent (Split-Path -Parent $Spike)
$Src = Join-Path $RepoWip "src"
$Build = Join-Path $Spike "build"
$Yak = "C:\Program Files\Rhino 8\System\Yak.exe"
$RhinoCode = "C:\Program Files\Rhino 8\System\RhinoCode.exe"
$Rhproj = Join-Path $Spike "LoopFlow.rhproj"
$CommandsDir = Join-Path $Spike "commands"
$ProductRui = Join-Path $RepoWip "docs\toolbar\LoopFlow.rui"
$Version = "2.6.0"

if (-not (Test-Path $Rhproj)) { throw "找不到 LoopFlow.rhproj" }
if (-not (Test-Path (Join-Path $CommandsDir "LFLanguage.py"))) { throw "找不到 commands\LFLanguage.py" }
if (-not (Test-Path $Src)) { throw "找不到 v2\src" }
if (-not (Test-Path $ProductRui)) { throw "找不到 v2\docs\toolbar\LoopFlow.rui" }
if ((Get-Item $ProductRui).Length -lt 1000) { throw "LoopFlow.rui looks empty" }

New-Item -ItemType Directory -Force -Path $Build | Out-Null
$Prepared = Join-Path $Build "LoopFlow.prepared.rhproj"
$Prepare = Join-Path $Spike "prepare_rhproj.py"
python $Prepare $Rhproj $Prepared
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

& $RhinoCode project build $Prepared --buildversion $Version --buildtarget 8.* --buildpath $Build
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$Stage = Get-ChildItem -Path $Build -Recurse -Filter "LoopFlow.rhp" | Select-Object -First 1
if (-not $Stage) { throw "RhinoCode 沒有產生 LoopFlow.rhp（專案可能沒有指令）" }
$StageDir = $Stage.Directory.FullName

$Lib = Join-Path $StageDir "lib"
if (Test-Path $Lib) { Remove-Item $Lib -Recurse -Force }
New-Item -ItemType Directory -Force -Path $Lib | Out-Null
Copy-Item -Recurse (Join-Path $Src "loopflow") (Join-Path $Lib "loopflow")
Get-ChildItem (Join-Path $Lib "loopflow") -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force
$GeneratedSrc = Join-Path $StageDir "src"
if (Test-Path $GeneratedSrc) { Remove-Item $GeneratedSrc -Force -Recurse }
# Replace generated LoopFlow.rui with the product toolbar from docs/toolbar.
$RuiPath = Join-Path $StageDir "LoopFlow.rui"
if (Test-Path $RuiPath) { Remove-Item $RuiPath -Force }
Copy-Item -Force $ProductRui $RuiPath
if (-not (Test-Path $RuiPath)) { throw "product LoopFlow.rui was not copied into the yak stage" }

$TemplatesDir = Join-Path $StageDir "templates"
New-Item -ItemType Directory -Force -Path $TemplatesDir | Out-Null
$Docs = Join-Path $RepoWip "docs"
$TagBlocks = Join-Path $Docs "Tag_Blocks_3dm\Tag_Blocks.3dm"
$DictTw = Get-ChildItem -LiteralPath $Docs -Recurse -Filter "LoopFlow_Dictionary_tw.xlsx" | Select-Object -First 1
$DictEn = Get-ChildItem -LiteralPath $Docs -Recurse -Filter "LoopFlow_Dictionary_en.xlsx" | Select-Object -First 1
if (-not (Test-Path -LiteralPath $TagBlocks)) { throw "missing Tag_Blocks.3dm" }
if (-not $DictTw) { throw "missing LoopFlow_Dictionary_tw.xlsx" }
if (-not $DictEn) { throw "missing LoopFlow_Dictionary_en.xlsx" }
Copy-Item -LiteralPath $TagBlocks (Join-Path $TemplatesDir "Tag_Blocks.3dm")
Copy-Item -LiteralPath $DictTw.FullName (Join-Path $TemplatesDir "LoopFlow_Dictionary_tw.xlsx")
Copy-Item -LiteralPath $DictEn.FullName (Join-Path $TemplatesDir "LoopFlow_Dictionary_en.xlsx")
foreach ($Guide in @("AI_GUIDE.md", "AI_GUIDE_TW.md")) {
    $GuidePath = Get-ChildItem -LiteralPath $Docs -Recurse -Filter $Guide | Select-Object -First 1
    if (-not $GuidePath) { throw "missing $Guide" }
    Copy-Item -LiteralPath $GuidePath.FullName (Join-Path $TemplatesDir $Guide)
}
$TagTemplates = Join-Path $RepoWip "fixtures\schema\tag_templates.json"
if (-not (Test-Path -LiteralPath $TagTemplates)) { throw "missing tag_templates.json" }
Copy-Item -LiteralPath $TagTemplates (Join-Path $TemplatesDir "tag_templates.json")

# Public user manuals, read by ai.guide(topic). Not copied to Documents\LoopFlow.
$HelpFiles = @(
    "USER_GUIDE_TW.md", "USER_GUIDE.md", "COMMANDS_TW.md", "COMMANDS.md",
    "Dictionary_GUIDE_TW.md", "Dictionary_GUIDE.md", "TAG_BLOCKS_TW.md", "TAG_BLOCKS.md"
)
$HelpDir = Join-Path $StageDir "help"
New-Item -ItemType Directory -Force -Path $HelpDir | Out-Null
foreach ($Help in $HelpFiles) {
    $HelpPath = Join-Path (Split-Path -Parent $RepoWip) "docs\$Help"
    if (-not (Test-Path -LiteralPath $HelpPath)) { throw "missing $Help" }
    Copy-Item -LiteralPath $HelpPath (Join-Path $HelpDir $Help)
}

$IconSrc = Join-Path $Spike "icon.png"
if (-not (Test-Path -LiteralPath $IconSrc)) { throw "missing packaging icon.png" }
Copy-Item -LiteralPath $IconSrc (Join-Path $StageDir "icon.png")

Get-ChildItem $StageDir -Filter "*.yak" | Remove-Item -Force

Copy-Item -Force (Join-Path $Spike "manifest.yml") (Join-Path $StageDir "manifest.yml")

Push-Location $StageDir
try {
    & $Yak build --platform win
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    $Built = Get-ChildItem *.yak | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if (-not $Built) { throw "yak build 沒有產生 .yak" }
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $Zip = [System.IO.Compression.ZipFile]::OpenRead($Built.FullName)
    try {
        $RuiInside = @($Zip.Entries | Where-Object { $_.FullName -like "*.rui" })
        if ($RuiInside.Count -ne 1) { throw "yak must contain exactly one rui" }
        if ($RuiInside[0].FullName -ne "LoopFlow.rui") { throw "yak rui must be named LoopFlow.rui" }
        if ($RuiInside[0].Length -lt 1000) { throw "packed LoopFlow.rui looks empty" }
        $ruiStream = $RuiInside[0].Open()
        try {
            $reader = New-Object System.IO.StreamReader($ruiStream)
            $ruiXml = $reader.ReadToEnd()
        }
        finally {
            $ruiStream.Dispose()
        }
        if ($ruiXml -match '<tool_bar_groups\s*/>') { throw "packed LoopFlow.rui has empty tool_bar_groups" }
        if ($ruiXml -notmatch '<tool_bar_group\s') { throw "packed LoopFlow.rui has no tool_bar_group" }
        $RequiredTemplates = @(
            "templates/Tag_Blocks.3dm",
            "templates/LoopFlow_Dictionary_tw.xlsx",
            "templates/LoopFlow_Dictionary_en.xlsx",
            "templates/AI_GUIDE.md",
            "templates/AI_GUIDE_TW.md",
            "templates/tag_templates.json"
        )
        $Names = @($Zip.Entries | ForEach-Object { $_.FullName -replace '\\','/' })
        foreach ($Required in $RequiredTemplates) {
            if ($Names -notcontains $Required) { throw "yak missing $Required" }
        }
        foreach ($Help in $HelpFiles) {
            if ($Names -notcontains "help/$Help") { throw "yak missing help/$Help" }
        }
        if ($Names -notcontains "icon.png") { throw "yak missing icon.png" }
    }
    finally {
        $Zip.Dispose()
    }
    Copy-Item -Force $Built.FullName $Build
    Write-Host "built $(Join-Path $Build $Built.Name)"
}
finally {
    Pop-Location
}
