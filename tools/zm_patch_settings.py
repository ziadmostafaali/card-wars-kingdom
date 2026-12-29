import sys

p = 'ProjectSettings/ProjectSettings.asset'
s = open(p, encoding='utf-8').read()
reps = [
    ("  scriptingBackend:\n    Android: 1\n", "  scriptingBackend:\n    Android: 0\n"),
    ("  managedStrippingLevel:\n    Android: 1\n", "  managedStrippingLevel:\n    Android: 0\n"),
    ("  stripEngineCode: 1\n", "  stripEngineCode: 0\n"),
    ("  il2cppCodeGeneration:\n    Android: 1\n", "  il2cppCodeGeneration:\n    Android: 0\n"),
    ("  AndroidTargetArchitectures: 3\n", "  AndroidTargetArchitectures: 1\n"),
]
for a, b in reps:
    n = s.count(a)
    if n != 1:
        print("PATCH FAIL (count %d): %r" % (n, a))
        sys.exit(1)
    s = s.replace(a, b)
open(p, 'w', encoding='utf-8').write(s)
print("PATCH OK")
