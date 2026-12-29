import re, sys, shutil, os, uuid

ROOT = '.'

# ---------- (a) unlimited money ----------
p = os.path.join(ROOT, 'Assets/Scripts/Assembly-CSharp/PlayerSaveData.cs')
s = open(p, encoding='utf-8').read()


def replace_prop(src, name, newbody):
    pat = re.compile(r'\tpublic int ' + name + r'\n\t\{.*?\n\t\}\n', re.S)
    m = pat.search(src)
    if not m:
        print('PROP NOT FOUND: ' + name)
        sys.exit(1)
    return src[:m.start()] + newbody + src[m.end():]


s = replace_prop(s, 'SoftCurrency', "\tpublic int SoftCurrency\n\t{\n\t\tget\n\t\t{\n\t\t\treturn 999999999;\n\t\t}\n\t\tset\n\t\t{\n\t\t}\n\t}\n")
s = replace_prop(s, 'PvPCurrency', "\tpublic int PvPCurrency\n\t{\n\t\tget\n\t\t{\n\t\t\treturn 999999999;\n\t\t}\n\t\tset\n\t\t{\n\t\t}\n\t}\n")

pairs = [
    ("\tpublic int HardCurrency\n\t{\n\t\tget\n\t\t{\n\t\t\treturn (int)_PaidHardCurrency + (int)_FreeHardCurrency;\n\t\t}\n\t}\n",
     "\tpublic int HardCurrency\n\t{\n\t\tget\n\t\t{\n\t\t\treturn 999999999;\n\t\t}\n\t}\n", 'HardCurrency'),
    ("\tpublic int PaidHardCurrency\n\t{\n\t\tget\n\t\t{\n\t\t\treturn _PaidHardCurrency;\n\t\t}\n\t}\n",
     "\tpublic int PaidHardCurrency\n\t{\n\t\tget\n\t\t{\n\t\t\treturn 999999999;\n\t\t}\n\t}\n", 'PaidHardCurrency'),
    ("\tpublic int FreeHardCurrency\n\t{\n\t\tget\n\t\t{\n\t\t\treturn _FreeHardCurrency;\n\t\t}\n\t}\n",
     "\tpublic int FreeHardCurrency\n\t{\n\t\tget\n\t\t{\n\t\t\treturn 999999999;\n\t\t}\n\t}\n", 'FreeHardCurrency'),
]
for a, b, lbl in pairs:
    if s.count(a) != 1:
        print('SNIPPET NOT FOUND: ' + lbl + ' count=' + str(s.count(a)))
        sys.exit(1)
    s = s.replace(a, b)


def replace_method(src, sig, newtext):
    pat = re.compile(r'\t' + re.escape(sig) + r'\n\t\{.*?\n\t\}\n', re.S)
    m = pat.search(src)
    if not m:
        print('METHOD NOT FOUND: ' + sig)
        sys.exit(1)
    if pat.search(src[m.end():]):
        print('METHOD DUPLICATE: ' + sig)
        sys.exit(1)
    return src[:m.start()] + newtext + src[m.end():]


empty = "\tpublic void %s\n\t{\n\t}\n"
okcb = "\tpublic void %s\n\t{\n\t\tif (callback != null)\n\t\t{\n\t\t\tcallback(new ActionResult { success = true });\n\t\t}\n\t}\n"
s = replace_method(s, 'public void ModifyPaidHardCurrency(int value, bool absolute = false)', empty % 'ModifyPaidHardCurrency(int value, bool absolute = false)')
s = replace_method(s, 'public void ModifyFreeHardCurrency(int value, bool absolute = false)', empty % 'ModifyFreeHardCurrency(int value, bool absolute = false)')
s = replace_method(s, 'public void ConsumeHardCurrency(int amount, string eventName)', empty % 'ConsumeHardCurrency(int amount, string eventName)')
s = replace_method(s, 'public void ConsumeHardCurrency2(int amount, string eventName, ActionCallback callback)', okcb % 'ConsumeHardCurrency2(int amount, string eventName, ActionCallback callback)')
s = replace_method(s, 'public void ConsumeHardCurrencyCustom(int amount, string eventName, ActionCallback callback)', okcb % 'ConsumeHardCurrencyCustom(int amount, string eventName, ActionCallback callback)')
open(p, 'w', encoding='utf-8').write(s)
print('MONEY PATCH OK')

# keep the game from flagging the huge currency balance as a hack on every save
p2 = os.path.join(ROOT, 'Assets/Scripts/Assembly-CSharp/PlayerInfoScript.cs')
s2 = open(p2, encoding='utf-8').read()
pat = re.compile(r'\tprivate void CheckSimpleHacking\(\)\n\t\{.*?\n\t\}\n', re.S)
m = pat.search(s2)
if not m or pat.search(s2[m.end():]):
    print('CheckSimpleHacking NOT FOUND')
    sys.exit(1)
s2 = s2[:m.start()] + "\tprivate void CheckSimpleHacking()\n\t{\n\t\tSaveData.ReadWriteParam = 1981;\n\t}\n" + s2[m.end():]
open(p2, 'w', encoding='utf-8').write(s2)
print('HACK FLAG PATCH OK')

# ---------- (b) Arabic default language ----------
lp = os.path.join(ROOT, 'Assets/Resources/languages/LocalizationSettings.asset')
ls = open(lp, encoding='utf-8').read()
for a, b in [('  useSystemLanguagePerDefault: 1\n', '  useSystemLanguagePerDefault: 0\n'),
             ('  defaultLangCode: EN\n', '  defaultLangCode: AR\n')]:
    if ls.count(a) != 1:
        print('LOCSET FAIL: ' + a.strip())
        sys.exit(1)
    ls = ls.replace(a, b)
open(lp, 'w', encoding='utf-8').write(ls)
en = os.path.join(ROOT, 'Assets/Resources/languages/EN_Sheet1.bytes')
ar = os.path.join(ROOT, 'Assets/Resources/languages/AR_Sheet1.bytes')
shutil.copyfile(en, ar)
meta = open(en + '.meta', encoding='utf-8').read()
meta = re.sub(r'guid: [0-9a-f]{32}', 'guid: ' + uuid.uuid4().hex, meta, count=1)
open(ar + '.meta', 'w', encoding='utf-8').write(meta)
print('ARABIC DEFAULT OK')
