using UnrealBuildTool;
public class NorthernSkyCityTarget : TargetRules
{
	public NorthernSkyCityTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("NorthernSkyCity");
	}
}
