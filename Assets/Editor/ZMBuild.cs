using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

public static class ZMBuild
{
    public static void BuildAndroid()
    {
        var list = new System.Collections.Generic.List<string>();
        foreach (var sc in EditorBuildSettings.scenes)
        {
            if (sc != null && sc.enabled) list.Add(sc.path);
        }
        if (list.Count == 0)
        {
            Debug.LogError("ZMBuild: no enabled scenes in EditorBuildSettings");
            EditorApplication.Exit(1);
            return;
        }
        Directory.CreateDirectory("android");
        var opts = new BuildPlayerOptions
        {
            scenes = list.ToArray(),
            locationPathName = "android/cardwars-kingdom.apk",
            target = BuildTarget.Android,
            options = BuildOptions.None
        };
        var report = BuildPipeline.BuildPlayer(opts);
        var summary = report.summary;
        Debug.Log("ZMBUILD result=" + summary.result + " size=" + summary.totalSize + " errors=" + summary.totalErrors);
        if (summary.result != BuildResult.Succeeded)
        {
            EditorApplication.Exit(1);
        }
    }
}
