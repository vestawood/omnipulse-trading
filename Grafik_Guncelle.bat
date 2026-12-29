@echo off
cd /d "D:\2- clime-uygulamalari\fibabanka"
git pull --rebase --autostash || goto hata
python grafik_yamasi.py || goto hata
git add app.py
git diff --cached --quiet && goto tamam
git commit -m "fix: grafikte guncel mum ve son fiyat cizgisi" || goto hata
:tamam
git push origin main || goto hata
echo TAMAMLANDI
pause
exit /b 0
:hata
echo HATA - yukaridaki mesaja bakin
pause
exit /b 1
