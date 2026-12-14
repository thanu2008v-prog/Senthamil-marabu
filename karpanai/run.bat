@echo off
chcp 65001 >nul
cd /d "%~dp0"
python meel_sothanai.py
python karpanai_ezhuthu.py
python kattamaippu_veliyeedu.py
python olai_pathippu.py
python olai_sothanai.py && python olai_tamil.py && python olai_moolam.py && python olai_kuriyeedu.py
python moolanool.py
python moolanool_sothanai.py && python moolanool_tamil.py
python moolanool_oppeedu.py
python nool_amaippu.py
python ezhuthu_oppeedu.py && python muzhu_attavanai.py
python vidhi_moolanool.py
python moolanool_sothanai.py veliyeedu\karpanai_vidhi_moolanool.txt
pause
