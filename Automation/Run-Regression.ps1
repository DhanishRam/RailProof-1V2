# Run from the R5 release. Keep local ADI models and binary raw files outside the release.
param([string]$Spice,[string]$Python,[switch]$Switching,[string]$LTspice,[string]$LTLibrary,
 [ValidateSet('All','Passives','R5','Legacy','Active')][string]$Study='All')
$ErrorActionPreference='Stop'
$stage=Join-Path $env:USERPROFILE 'Documents\RP1V2_Stage'
if(-not $Spice){$Spice=Join-Path $stage 'ng\Library\bin\ngspice_con.exe'}
if(-not $Python){
 $node=Get-Command node.exe -ErrorAction SilentlyContinue
 if($node){$p=Join-Path (Split-Path (Split-Path (Split-Path $node.Source))) 'python\python.exe'
 if(Test-Path $p){$Python=$p}}
 if(-not $Python){$Python='python.exe'}
}
$sim=Join-Path (Split-Path $PSScriptRoot) 'Simulation'
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$run=Join-Path $sim "Rerun-$stamp"
New-Item -ItemType Directory -Path $run | Out-Null
function Invoke-RailAnalysis([string]$scriptFile,[string[]]$params0){
 & $Python (Join-Path $PSScriptRoot $scriptFile) @params0
 if($LASTEXITCODE -ne 0){throw "Review $scriptFile"}
}
if($Study -ne 'Active'){
 if(-not (Test-Path -LiteralPath $Spice)){$Spice=(Get-Command -Name $Spice -CommandType Application).Source}
 if($Study -ne 'R5'){
  Invoke-RailAnalysis 'regress.py' @($Spice)
  Invoke-RailAnalysis 'launch.py' @($Spice)
  Invoke-RailAnalysis 'guardband.py' @($Spice,"$run\R4Bias")
 }
 if($Study -ne 'Legacy'){
  Invoke-RailAnalysis 'r5pass.py' @($Spice,"$run\Events")
  Invoke-RailAnalysis 'corners5.py' @($Spice,"$run\Corners")
  Invoke-RailAnalysis 'phasors.py' @("$run\Corners")
  Invoke-RailAnalysis 'bias5.py' @($Spice,"$run\Bias")
  Invoke-RailAnalysis 'budget.py' @($Spice,"$run\Corners","$run\Budget")
  Invoke-RailAnalysis 'envelope.py' @($Spice,"$run\Budget")
  Invoke-RailAnalysis 'pairs.py' @($Spice,"$run\Budget","$run\Selected")
  Invoke-RailAnalysis 'pairs.py' @($Spice,"$run\Budget","$run\P01",'--oriented')
 }
}
if($Switching -or $Study -eq 'Active'){
 if(-not $LTspice){$LTspice=Join-Path $stage 'LT\LTspice.exe'}
 if(-not $LTLibrary){$LTLibrary=Join-Path $env:LOCALAPPDATA 'LTspice\lib'}
 $job=Join-Path $env:TEMP "R5Switch-$stamp"
 New-Item -ItemType Directory -Path $job | Out-Null
 Get-ChildItem "$sim\Converter" -File | Where-Object {$_.Extension -in '.cir','.inc'} | Copy-Item -Destination $job
 Copy-Item -LiteralPath "$LTLibrary\sub\LTC3605.sub","$LTLibrary\cmp\standard.dio" -Destination $job
 Write-Output "Local models and raw data are in $job. Keep these private."
 foreach($case in 'standalone','R5','Phase','Line','Fine','Full','Half','Common','Quarter'){
  $proc=Start-Process -FilePath $LTspice -WindowStyle Hidden -WorkingDirectory $job -ArgumentList "-b $case.cir" -PassThru -Wait
  if($proc.ExitCode -ne 0 -or -not(Select-String -LiteralPath "$job\$case.log" -Pattern 'Total elapsed time')){throw "Check $job\$case.log"}
  Copy-Item -LiteralPath "$job\$case.log" -Destination $run
  Get-Content "$job\$case.log" | Select-String '^(reg|ripple|ts|t10|alo|ahi|bmv|vinlo|vinhi|start_vin):'
 }
 Invoke-RailAnalysis 'loop_check.py' @($job,'Full','Half')
 Invoke-RailAnalysis 'waveforms.py' @($job,$run)
 Invoke-RailAnalysis 'spikes.py' @($job,$run)
 Get-ChildItem -LiteralPath $job -Filter '*.csv' | Copy-Item -Destination $run
}
Write-Output "R5 results in $run. The reference and R0 to R4 runs have separate timestamped folders."
