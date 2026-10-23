param(
    [string]$Interpreter,
    [Parameter(Position = 0, ValueFromRemainingArguments = $true)]
    [string[]]$PythonArgs
)

# Use an existing interpreter only. The AI can supply a host-discovered runtime.
$ErrorActionPreference = 'Continue'
$candidates = @()
if ($Interpreter) {
    if (Test-Path -LiteralPath $Interpreter -PathType Leaf) {
        $candidates += (Get-Item -LiteralPath $Interpreter).FullName
    }
} else {
    foreach ($name in @('python', 'python3')) {
        $candidates += @(Get-Command $name -CommandType Application -All -ErrorAction SilentlyContinue |
            Where-Object { $_.Source -notmatch '[\\/]WindowsApps[\\/]' } |
            Select-Object -ExpandProperty Source)
    }
}

$probe = "import sys,argparse,hashlib,json,pathlib,subprocess,unittest; print('hub-python-ready' if sys.version_info >= (3,10) else 'unsupported')"
foreach ($candidate in @($candidates | Select-Object -Unique)) {
    try {
        $result = @(& $candidate -B -c $probe 2>$null)
        $ready = $LASTEXITCODE -eq 0 -and ($result -join "`n").Trim() -eq 'hub-python-ready'
    } catch {
        $ready = $false
    }
    if ($ready) {
        if (-not $PythonArgs) {
            [ordered]@{ kind = 'hub-python'; format_version = 1; status = 'passed'; interpreter = $candidate } |
                ConvertTo-Json -Compress
            exit 0
        }
        & $candidate @PythonArgs
        exit $LASTEXITCODE
    }
}

[ordered]@{
    kind = 'hub-python'
    format_version = 1
    status = 'blocked'
    reason = 'No working Python 3.10+ found. Supply an existing host runtime with -Interpreter, or load task context manually.'
    manual_context_available = $true
} | ConvertTo-Json -Compress
exit 3
