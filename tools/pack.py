"""Build a Windows portable archive from an explicit file list only."""
import json
import zipfile
from pathlib import Path

repo = Path(__file__).resolve().parents[1]
plugin = repo / 'plugins/bidmaster'
version = json.loads((plugin/'.codebuddy-plugin/plugin.json').read_text('utf-8'))['version']
name = 'BidMaster-SkillPack-v' + version
out = repo.parent / (name+'.zip')
files = {
    'bidmaster': [],
    'tender-analysis': ['references/checklist.md','references/output-templates.md'],
    'bid-drafting': ['references/section-skeletons.md','references/wording-patterns.md'],
    'bid-compliance-check': ['references/'+x+'.md' for x in ('final-check','industry-iron-remover','rejection-checklist')],
    'company-profile': ['references/ledger-template.md'],
    'bidmaster-workbench': ['assets/workbench.html'],
    'bid-price-check': ['scripts/check.py'],
}
paths = ['skills/'+k+'/'+v for k,items in files.items() for v in ['SKILL.md']+items]
contents = {n:(plugin/n).read_bytes() for n in paths}
contents['LICENSE'] = (repo/'LICENSE').read_bytes()
# The installer stages and compares all files before making any change. It never
# deletes the old installation; it retains a dated copy outside the skills tree.
bat = r'''@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "BM_SRC=%~dp0skills"
set "BM_HOME=%USERPROFILE%\.workbuddy"
set "BM_DST=%BM_HOME%\skills"
set "BM_RUN=%BM_HOME%\bidmaster-backups\v@VERSION@-%RANDOM%-%RANDOM%"
set "BM_NAMES=@NAMES@"
if not defined USERPROFILE goto fail
if not exist "%BM_SRC%\" goto fail
if exist "%BM_RUN%" goto fail
for %%D in (%BM_NAMES%) do (
  if not exist "%BM_SRC%\%%D\SKILL.md" goto fail
  if exist "%BM_DST%\%%D" (
    fsutil reparsepoint query "%BM_DST%\%%D" >nul 2>nul && goto linked
    if not exist "%BM_DST%\%%D\SKILL.md" goto fail
    findstr /B /L /C:"name: %%D" "%BM_DST%\%%D\SKILL.md" >nul || goto fail
  )
)
mkdir "%BM_RUN%\old" || goto fail
if not exist "%BM_DST%" mkdir "%BM_DST%"
if not exist "%BM_DST%\" goto fail
for %%D in (%BM_NAMES%) do (
  xcopy "%BM_SRC%\%%D" "%BM_RUN%\stage\%%D\" /E /I /Y /Q >nul
  if errorlevel 1 goto fail
)
@VERIFY@
for %%D in (%BM_NAMES%) do (
  if exist "%BM_DST%\%%D" (
    move "%BM_DST%\%%D" "%BM_RUN%\old\%%D" >nul || goto rollback
  )
  move "%BM_RUN%\stage\%%D" "%BM_DST%\%%D" >nul || goto rollback
)
echo [OK] BidMaster @VERSION@ - 7 skills installed.
echo Previous version: "%BM_RUN%\old"
echo Restart WorkBuddy and open a new chat.
if not defined BIDMASTER_TEST pause
exit /b 0
:rollback
for %%D in (%BM_NAMES%) do (
  if not exist "%BM_RUN%\stage\%%D" if exist "%BM_DST%\%%D" move "%BM_DST%\%%D" "%BM_RUN%\stage\%%D" >nul
  if exist "%BM_RUN%\old\%%D" if not exist "%BM_DST%\%%D" move "%BM_RUN%\old\%%D" "%BM_DST%\%%D" >nul
)
echo [ERROR] Rollback attempted. Check backup: "%BM_RUN%\old"
goto fail
:linked
echo [ERROR] Linked development installation found. Do not overwrite.
:fail
echo [ERROR] Installation not complete. Keep the original package and backups.
if not defined BIDMASTER_TEST pause
exit /b 1
'''
checks=[]
for rel in paths:
    win = rel[len('skills/'):].replace('/','\\')
    checks.append(f'fc /b "%BM_SRC%\\{win}" "%BM_RUN%\\stage\\{win}" >nul || goto fail')
bat=bat.replace('@VERSION@',version).replace('@NAMES@',' '.join(files)).replace('@VERIFY@','\n'.join(checks))
contents['install-windows.bat']=bat.replace('\n','\r\n').encode('ascii')
contents['README.txt']=f'''BidMaster 标书助手 v{version} · Windows 试用版

装一次就行，不用 Git、Python 或管理员权限。先安装公司允许的 WorkBuddy 桌面版（官网 https://www.workbuddy.cn/）。
1. 旧工作台用户先分别导出清单和自查，记下项目名、截止时间及原页面路径。关闭工作台，完全退出 WorkBuddy。
2. 解压整个压缩包，不能在压缩包里面运行。双击 install-windows.bat。只有出现 [OK] 且显示 7 skills installed 才算成功。若出现 [ERROR] 请保留窗口截图并联系维护人，不要删除旧文件。
3. 启动 WorkBuddy，新建对话。先用不含公司真实数据的例子测试：“帮我核对报价：甲型本体100元，配件每件5元共2件，成套表写120元，差多少？”应复算110元，列差额10元，不擅改价。

审查和核价默认逐项列出：问题描述、原标书页码（先写章节/条款号及标题，再写正文/文件页码）、原文依据、风险等级、修改建议。正文页码看页脚，文件页码从封面算起。跨页差异分开标注。页码待核时按提示搜索关键词，或补充同一版本的定稿 PDF。电子表格无固定页码时按工作表及单元格定位。

日常用法（直接复制给助手）：
- 拖入采购文件和补遗：按标包列截止、资格、评分和需要技术部确认的工况，生成工作台清单。
- 拖入已批准的产品资料：按型号匹配证书附页和业绩，缺的先标待核，再按指定格式起草。
- 拖入同一版本的分项表、成套价和开标表：逐型号复算，不改原价。
- 招标文件和投标定稿一起给：按原要求编号复查，列未关闭问题。只给投标稿不能判能否投标。

工作台：说“打开标书工作台”，或从已安装的 %USERPROFILE%\\.workbuddy\\skills\\bidmaster-workbench\\assets\\workbench.html 打开。固定浏览器和路径。新标包点新建，不是改名。旧版仅日期需补时间。换电脑先备份全部项目，恢复为副本。备份明文，禁止放入机密底稿。不同路径不保证自动迁移，必要时从原页面导出后导入并人工核对自查。以平台截止时刻为准。
程序更新前旧技能保留在安装窗口列出的 old 目录（不含浏览器记录），如需回退请联系维护人。目录联接开发机不要运行此安装包。
AI 文件处理受所选宿主与公司保密要求限制，先脱敏。报价、承诺、签章、递交由公司负责人确认。到期筛查按请求进行，不会后台通知。可选本地复算脚本才需要 Python。
许可全文见 LICENSE。
'''.replace('\n','\r\n').encode('utf-8-sig')
with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED) as z:
    for n,blob in contents.items():
        z.writestr(name+'/'+n,blob)
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None and len(z.namelist())==len(contents)
    assert all(z.read(name+'/'+n)==b for n,b in contents.items())
print(out, out.stat().st_size, len(contents), 'files verified')
