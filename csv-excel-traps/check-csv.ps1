param([string]$file = "orders-2026-10.csv")   # the guide uses $env:USERPROFILE\Documents\orders-2026-10.csv
$rows = Import-Csv -LiteralPath $file -Encoding UTF8
$line = 1
$report = foreach ($row in $rows) {
  $line++
  foreach ($cell in $row.PSObject.Properties) {
    $v = [string]$cell.Value
    $why = $null
    if ($v -match '^0\d+$') { $why = 'leading zero would be dropped' }
    elseif ($v -match '^\d{16,}$') { $why = 'over 15 digits: the end would become zeros' }
    elseif ($v -match '^\d+(\.\d+)?E[+-]?\d+$') { $why = 'digits around E: read as scientific notation' }
    elseif ($v -match '^(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\d{1,2}$') { $why = 'letters then a number: may become a date' }
    elseif ($v -match '^[=+\-@]') { $why = 'starts like a formula' }
    if ($why) { [pscustomobject]@{ Row = $line; Column = $cell.Name; Value = $v; Why = $why } }
  }
}
$report | Format-Table -AutoSize
