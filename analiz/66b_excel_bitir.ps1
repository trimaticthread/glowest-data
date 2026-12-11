# 66_rapor_excel.py ciktisini Excel'de hesaplatir, satir yuksekliklerini ayarlar, gruplari kapatir ve kaydeder.
#   powershell -ExecutionPolicy Bypass -File analiz/66b_excel_bitir.ps1
$yol = 'C:\Users\Trimatic\Desktop\GlowGuide_Rapor\1_GlowGuide_Fotograf_Raporu.xlsx'
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false
$xl.DisplayAlerts = $false
try {
    $wb = $xl.Workbooks.Open($yol)
    $xl.CalculateFull()
    foreach ($ad in @('Tüm Ürünler', 'Fotoğrafı Hazır', 'Bekleyenler', 'Adı Değişenler', 'Yeni Ürünler', 'Kapsam Dışı', 'Uygulamada Olmayanlar')) {
        $ws = $wb.Worksheets.Item($ad)
        $ws.Range('A5', $ws.Cells($ws.UsedRange.Rows.Count + 4, 1)).EntireRow.AutoFit() | Out-Null
    }
    foreach ($ad in @('Fotoğrafı Hazır', 'Bekleyenler', 'Yeni Ürünler', 'Kapsam Dışı')) {
        $wb.Worksheets.Item($ad).Outline.ShowLevels(1) | Out-Null
    }
    $wb.Worksheets.Item('Özet').Activate()
    $wb.Save()
    $wb.Close($true)
    'tamam'
} finally {
    $xl.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($xl) | Out-Null
}
