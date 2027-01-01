[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$Compiler,[Parameter(Mandatory=$true)][string]$TestDirectory)
$ErrorActionPreference='Stop'
$base=Split-Path -Parent $PSScriptRoot
$source=Join-Path $base 'Source\.private-identity'
$rustbin=Split-Path -Parent $Compiler
$gnu=Join-Path (Split-Path -Parent $rustbin) 'lib\rustlib\x86_64-pc-windows-gnu\bin\self-contained'
$originalPath=$env:Path
Add-Type -AssemblyName System.Drawing
[void][IO.Directory]::CreateDirectory($TestDirectory)
$env:PW_QA_ALPHA=(Resolve-Path -LiteralPath $TestDirectory).Path
$env:PW_TEST_PRODUCT=(Get-Content -LiteralPath (Join-Path $base 'Identity.json') -Raw -Encoding UTF8|ConvertFrom-Json).displayName
$tests=@(@('Powehi.png','product.alpha',128),@('CloudzSoftworksIcon.png','publisher.alpha',512))
foreach($pair in $tests){
    $inputPath=Join-Path $source $pair[0]
    $im=[Drawing.Bitmap]::FromFile($inputPath)
    try{
        if($im.Width -ne $pair[2] -or $im.Height -ne $pair[2]){throw 'An icon dimension changed.'}
        $out=[byte[]]::new($im.Width*$im.Height)
        for($y=0;$y -lt $im.Height;$y++){
            for($x=0;$x -lt $im.Width;$x++){
                $out[$im.Width*$y+$x]=$im.GetPixel($x,$y).A
            }
        }
        [IO.File]::WriteAllBytes((Join-Path $env:PW_QA_ALPHA $pair[1]),$out)
    }finally{$im.Dispose()}
}
try{
    $env:Path=$gnu+';'+$rustbin+';'+$originalPath
    $program=Join-Path $TestDirectory 'setting-view-tests.exe'
    & $Compiler --edition 2024 --test -Dwarnings -C link-self-contained=yes -C linker=x86_64-w64-mingw32-gcc.exe (Join-Path $PSScriptRoot 'header_contract.rs') -o $program
    if($LASTEXITCODE -ne 0){throw 'The isolated Settings source did not compile.'}
    $result=& $program --nocapture --test-threads=1 2>&1
    $status=$LASTEXITCODE
    $result|ForEach-Object {$_.ToString()}
    if($status -ne 0){throw 'The Settings checks failed.'}
    $preamble="Local Rust header tests "+[DateTime]::UtcNow.ToString("s")+"Z"+[Environment]::NewLine+"Production cloudz.rs and cloudz_ink.rs. Test layout adapter. PNG alpha from System.Drawing. No Phoenix runtime or third-party launcher executed."+[Environment]::NewLine
    $reports=[IO.Directory]::CreateDirectory((Join-Path $base 'Evidence'))
    [IO.File]::WriteAllText((Join-Path $reports.FullName 'Settings-view-results.txt'),$preamble+($result -join [Environment]::NewLine),[Text.UTF8Encoding]::new($false))
} finally {$env:Path=$originalPath}
