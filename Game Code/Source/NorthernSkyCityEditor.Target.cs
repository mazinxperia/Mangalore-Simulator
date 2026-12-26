using UnrealBuildTool;
public class NorthernSkyCityEditorTarget : TargetRules
{
	public NorthernSkyCityEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("NorthernSkyCity");
	}
}
