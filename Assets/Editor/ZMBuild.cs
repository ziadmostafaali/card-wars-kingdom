using System;
using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

public static class ZMBuild
{
    static void LogDiag()
    {
        string sdk = Environment.GetEnvironmentVariable("ANDROID_HOME") ?? Environment.GetEnvironmentVariable("ANDROID_SDK_ROOT");
        string jdk = Environment.GetEnvironmentVariable("JAVA_HOME");
        string ndk = Environment.GetEnvironmentVariable("ANDROID_NDK_HOME");
        Debug.Log("ZMBUILD diag: ANDROID_HOME=" + sdk + " JAVA_HOME=" + jdk + " NDK=" + ndk);
        Debug.Log("ZMBUILD diag prefs: AndroidSdkRoot=" + EditorPrefs.GetString("AndroidSdkRoot") +
                  " JdkPath=" + EditorPrefs.GetString("JdkPath") +
                  " AndroidNdkRoot=" + EditorPrefs.GetString("AndroidNdkRoot"));
        try
        {
            if (!string.IsNullOrEmpty(sdk) && Directory.Exists(sdk))
                EditorPrefs.SetString("AndroidSdkRoot", sdk);
            if (!string.IsNullOrEmpty(jdk) && Directory.Exists(jdk))
                EditorPrefs.SetString("JdkPath", jdk);
            if (!string.IsNullOrEmpty(ndk) && Directory.Exists(ndk))
                EditorPrefs.SetString("AndroidNdkRoot", ndk);
        }
        catch (Exception e)
        {
            Debug.Log("ZMBUILD diag prefs set failed: " + e.Message);
        }
        bool supported = BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.Android, BuildTarget.Android);
        Debug.Log("ZMBUILD diag: Android target supported=" + supported + " unity=" + Application.unityVersion);
    }

    public static void BuildAndroid()
    {
        LogDiag();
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
        try
        {
            var report = BuildPipeline.BuildPlayer(opts);
            var summary = report.summary;
            Debug.Log("ZMBUILD result=" + summary.result + " size=" + summary.totalSize + " errors=" + summary.totalErrors);
            if (summary.result != BuildResult.Succeeded)
            {
                Debug.LogError("ZMBUILD build failed: result=" + summary.result + " errors=" + summary.totalErrors);
                EditorApplication.Exit(1);
                return;
            }
        }
        catch (Exception e)
        {
            Debug.LogError("ZMBUILD EXCEPTION in BuildPlayer: " + e);
            EditorApplication.Exit(1);
        }
    }
}
