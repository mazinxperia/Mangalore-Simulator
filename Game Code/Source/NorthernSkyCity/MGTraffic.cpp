#include "MGTraffic.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/AudioComponent.h"
#include "Sound/SoundAttenuation.h"
#include "Kismet/GameplayStatics.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/Pawn.h"
#include "Engine/World.h"
#include "Components/SpotLightComponent.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialParameterCollection.h"

static const FVector Away(0, 0, -300000);
static const float CellSize = 10000.f;

AMGTraffic::AMGTraffic() { PrimaryActorTick.bCanEverTick = true; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); }

UInstancedStaticMeshComponent* AMGTraffic::Make(UStaticMesh* M, int32 N, int32 Data, bool Shadow, float Far)
{
	if (!M) return nullptr;
	UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(M); C->SetNumCustomDataFloats(Data); C->SetCastShadow(Shadow); C->SetCullDistances(FMath::RoundToInt(Far * .92f), FMath::RoundToInt(Far));
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetGenerateOverlapEvents(false); C->bAffectDistanceFieldLighting = false; C->SetCanEverAffectNavigation(false);
	C->SetupAttachment(RootComponent); C->RegisterComponent();
	for (int32 i = 0; i < N; i++) C->AddInstance(FTransform(FQuat::Identity, Away), true);
	return C;
}

void AMGTraffic::BeginPlay()
{
	Super::BeginPlay(); Rnd.GenerateNewSeed();
	const int32 L = First.Num() - 1;
	if (L < 1 || Rides.Num() == 0 || NextFirst.Num() != L + 1 || Junction.Num() != L || PtSpeed.Num() != Pts.Num()) { SetActorTickEnabled(false); return; }
	Along.SetNumZeroed(Pts.Num()); Len.SetNumZeroed(L);
	for (int32 l = 0; l < L; l++)
	{
		for (int32 p = First[l] + 1; p < First[l + 1]; p++) Along[p] = Along[p - 1] + FVector::Dist(Pts[p], Pts[p - 1]);
		Len[l] = Along[First[l + 1] - 1];
		if (Junction[l] < 0) for (int32 p = First[l]; p < First[l + 1]; p += 3) Cells.FindOrAdd(FIntPoint(FMath::FloorToInt(Pts[p].X / CellSize), FMath::FloorToInt(Pts[p].Y / CellSize))).Add(p);
	}
	for (int32 r = 0; r < Rides.Num(); r++)
	{
		const FMGRide& R = Rides[r]; const float Far = R.Sort == 1 ? 24000.f : 42000.f;
		Bodies.Add(Make(R.Body, R.Count, 4, true, Far)); Panes.Add(Make(R.Glass, R.Count, 0, false, 16000.f)); Men.Add(Make(R.Driver, R.Count, 2, R.Sort == 1, R.Sort == 1 ? 24000.f : 6000.f));
		for (int32 i = 0; i < R.Count; i++) { FCar C; C.Ride = r; C.Slot = i; C.Seed = Rnd.FRand(); Cars.Add(C); }
	}
	Fade = NewObject<USoundAttenuation>(this); Fade->Attenuation.bAttenuate = true; Fade->Attenuation.bSpatialize = true; Fade->Attenuation.AttenuationShapeExtents = FVector(350.f, 0, 0); Fade->Attenuation.FalloffDistance = 4200.f; Fade->Attenuation.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound;
	for (int32 i = 0; i < 6; i++)
	{
		UAudioComponent* A = NewObject<UAudioComponent>(this); A->SetupAttachment(RootComponent); A->bAutoActivate = false; A->SetSound(i < 3 ? EngineSound : BikeSound); A->AttenuationSettings = Fade; A->RegisterComponent(); Voices.Add(A); VoiceOf.Add(-1);
	}
	for (int32 i = 0; i < 3; i++)
	{
		USpotLightComponent* B = NewObject<USpotLightComponent>(this); B->SetMobility(EComponentMobility::Movable); B->SetupAttachment(RootComponent); B->SetIntensityUnits(ELightUnits::Candelas); B->SetIntensity(BeamPower); B->SetAttenuationRadius(2600.f); B->SetInnerConeAngle(12.f); B->SetOuterConeAngle(34.f);
		B->SetLightColor(FLinearColor(1.f, .90f, .74f)); B->SetCastShadows(false); B->SetVisibility(false); B->SetVolumetricScatteringIntensity(.4f); B->RegisterComponent(); Beams.Add(B); BeamOf.Add(-1);
	}
	TArray<AActor*> F; UGameplayStatics::GetAllActorsWithTag(this, TEXT("Crowd"), F); for (AActor* A : F) Folk.Add(A);
}

FVector AMGTraffic::Point(int32 Lane, float S, float* Speed) const
{
	int32 a = First[Lane], b = First[Lane + 1] - 1; S = FMath::Clamp(S, 0.f, Len[Lane]);
	while (b - a > 1) { const int32 m = (a + b) / 2; if (Along[m] <= S) a = m; else b = m; }
	const float t = (S - Along[a]) / FMath::Max(Along[b] - Along[a], 1.f);
	if (Speed) *Speed = FMath::Lerp(PtSpeed[a], PtSpeed[b], t);
	return FMath::Lerp(Pts[a], Pts[b], t);
}

int32 AMGTraffic::Choose(int32 Lane, int32 Sort)
{
	const int32 a = NextFirst[Lane], n = NextFirst[Lane + 1] - a;
	if (n <= 0) return -1;
	float Sum = 0; TArray<float, TInlineAllocator<8>> W;
	for (int32 i = 0; i < n; i++)
	{
		int32 q = NextLane[a + i]; if (Junction[q] >= 0 && NextFirst[q + 1] > NextFirst[q]) q = NextLane[NextFirst[q]];
		float w = Rank[q] <= 2 ? 1.f : Rank[q] == 3 ? .6f : .16f; if (Sort >= 3 && Rank[q] > 3) w = .0001f; W.Add(w); Sum += w;
	}
	float r = Rnd.FRand() * Sum; for (int32 i = 0; i < n; i++) { r -= W[i]; if (r <= 0) return NextLane[a + i]; }
	return NextLane[a + n - 1];
}

void AMGTraffic::Remove(FCar& C)
{
	C.Live = false; const FTransform T(FQuat::Identity, Away);
	if (Bodies[C.Ride]) Bodies[C.Ride]->UpdateInstanceTransform(C.Slot, T, true, true, true);
	if (Panes[C.Ride]) Panes[C.Ride]->UpdateInstanceTransform(C.Slot, T, true, true, true);
	if (Men[C.Ride]) Men[C.Ride]->UpdateInstanceTransform(C.Slot, T, true, true, true);
}

bool AMGTraffic::Place(const FVector& Eye, const FVector& Look, const FVector& Man)
{
	const FIntPoint Mid(FMath::FloorToInt(Eye.X / CellSize) + Rnd.RandRange(-2, 2), FMath::FloorToInt(Eye.Y / CellSize) + Rnd.RandRange(-2, 2));
	const TArray<int32>* Cell = Cells.Find(Mid); if (!Cell || Cell->Num() == 0) return false;
	const int32 p = (*Cell)[Rnd.RandHelper(Cell->Num())]; const FVector P = Pts[p]; const float D = FVector::Dist2D(P, Eye);
	const bool Seen = FVector::DotProduct((P - Eye).GetSafeNormal(), Look) > .45f;
	if (D < (Seen ? 17000.f : 5000.f) || D > 25000.f || FVector::Dist(P, Man) < 4500.f) return false;
	int32 l = 0, h = First.Num() - 1; while (h - l > 1) { const int32 m = (l + h) / 2; if (First[m] <= p) l = m; else h = m; }
	const int32 K = Rank[l]; if (Rnd.FRand() > (K <= 1 ? 1.f : K == 2 ? .9f : K == 3 ? .6f : .10f)) return false;
	for (const FCar& O : Cars) if (O.Live && FVector::DistSquared(O.At, P) < FMath::Square(1500.f)) return false;
	const int32 s0 = Rnd.RandHelper(Cars.Num());
	for (int32 k = 0; k < Cars.Num(); k++)
	{
		FCar& C = Cars[(s0 + k) % Cars.Num()]; if (C.Live) continue;
		const FMGRide& R = Rides[C.Ride]; if (R.Sort >= 3 && K > 3) continue;
		C = FCar{ C.Ride, C.Slot }; C.Lane = l; C.S = Along[p]; C.Seed = Rnd.FRand(); C.Live = true; C.Fresh = true; C.Next = Choose(l, R.Sort); float V; Point(l, C.S, &V); C.V = V * .7f; C.At = P;
		if (Bodies[C.Ride])
		{
			const FLinearColor Q = R.Paint.Num() ? R.Paint[Rnd.RandHelper(R.Paint.Num())] : FLinearColor(-1, -1, -1); const float d[4] = { Q.R, Q.G, Q.B, 1.f };
			for (int32 i = 0; i < 4; i++) Bodies[C.Ride]->SetCustomDataValue(C.Slot, i, d[i], i == 3);
		}
		if (Men[C.Ride]) { Men[C.Ride]->SetCustomDataValue(C.Slot, 0, 0.f); Men[C.Ride]->SetCustomDataValue(C.Slot, 1, C.Seed, true); }
		return true;
	}
	return false;
}

void AMGTraffic::Show(FCar& C, float Dt)
{
	const FMGRide& R = Rides[C.Ride]; const float Base = R.Length * .56f; float Sf = C.S - R.Length * .2f, Sr = Sf - Base;
	auto At = [&](float S) { if (S >= 0) return Point(C.Lane, S); if (C.Prev >= 0) return Point(C.Prev, FMath::Max(0.f, Len[C.Prev] + S)); const FVector A = Point(C.Lane, 0), B = Point(C.Lane, 150.f); return A + (B - A).GetSafeNormal() * S; };
	const FVector F = At(Sf), B = At(Sr); FVector D = (F - B).GetSafeNormal(); if (D.IsNearlyZero()) D = C.Dir;
	float Turn = 0; if (!C.Fresh && Dt > 0) Turn = FMath::FindDeltaAngleRadians(FMath::Atan2(C.Dir.Y, C.Dir.X), FMath::Atan2(D.Y, D.X)) / Dt;
	const float Lean = R.Sort == 1 ? FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan(C.V * Turn / 9.81f)), -18.f, 18.f) : FMath::Clamp(-Turn * C.V * .35f, -1.6f, 1.6f); C.Lean = C.Fresh ? 0 : FMath::FInterpTo(C.Lean, Lean, Dt, 4.f);
	FRotator Rot = D.Rotation(); Rot.Roll = C.Lean; const FTransform T(Rot, (F + B) * .5f); C.At = T.GetLocation(); C.Dir = D;
	if (Bodies[C.Ride]) Bodies[C.Ride]->UpdateInstanceTransform(C.Slot, T, true, false, C.Fresh);
	if (Panes[C.Ride]) Panes[C.Ride]->UpdateInstanceTransform(C.Slot, T, true, false, C.Fresh);
	if (Men[C.Ride]) Men[C.Ride]->UpdateInstanceTransform(C.Slot, FTransform(FRotator(0, -90, 0), R.DriverAt) * T, true, false, C.Fresh);
	C.Fresh = false;
}

void AMGTraffic::Tick(float Dt)
{
	Super::Tick(Dt);
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0); if (!PC || !PC->PlayerCameraManager) return;
	Dt = FMath::Min(Dt, .1f); const FVector Eye = PC->PlayerCameraManager->GetCameraLocation(), Look = PC->PlayerCameraManager->GetCameraRotation().Vector(); const APawn* Man = PC->GetPawn(); const FVector ManAt = Man ? Man->GetActorLocation() : Away;
	SetT -= Dt;
	if (SetT <= 0)      // the setting "Vehicles" of the menu: few, normal, many
	{
		SetT = 2.f; int32 Level = 1; if (Numbers) Dark = UKismetMaterialLibrary::GetScalarParameterValue(this, Numbers, TEXT("Lamps")); TArray<AActor*> All; static TWeakObjectPtr<AActor> Set;
		if (!Set.IsValid()) { UGameplayStatics::GetAllActorsOfClass(this, AActor::StaticClass(), All); for (AActor* A : All) if (A->GetClass()->GetName().StartsWith(TEXT("BP_SettingsCity"))) { Set = A; break; } }
		if (Set.IsValid()) if (const FIntProperty* P = FindFProperty<FIntProperty>(Set->GetClass(), TEXT("CarNow"))) Level = P->GetPropertyValue_InContainer(Set.Get());
		Want = Level <= 0 ? 18 : Level == 1 ? 52 : 80;
	}
	Moving = 0; for (const FCar& C : Cars) Moving += C.Live;
	for (int32 i = 0; i < 24 && Moving < FMath::Min(Want, Cars.Num()); i++) Moving += Place(Eye, Look, ManAt);
	for (FCar& C : Cars)      // how far is free road, for everybody with the same old positions
	{
		if (!C.Live) continue;
		const FMGRide& R = Rides[C.Ride]; const float D = FVector::Dist2D(C.At, Eye); const bool Seen = FVector::DotProduct((C.At - Eye).GetSafeNormal(), Look) > .4f;
		if (D > 32000.f || (Moving > Want && D > 9000.f && !Seen) || (C.Wait > 25.f && !Seen && D > 3000.f)) { Remove(C); Moving--; continue; }
		float Gap = 1e6f, Lead = 0.f, Way = -C.S; int32 l = C.Lane, Nx = C.Next; bool Hold = false;
		for (int32 q = 0; q < 6 && Way < 7000.f && l >= 0; q++)
		{
			for (const FCar& O : Cars) if (O.Live && &O != &C && O.Lane == l) { const float g = Way + O.S - (q == 0 ? 0 : 0) ; if (g > 0 || (g == 0 && &O > &C)) { const float f = g - Rides[O.Ride].Length; if (f < Gap) { Gap = f; Lead = O.V; } } }
			if (R.Sort == 3 && StopAt[l] >= 0 && C.Halted != l) { const float f = Way + StopAt[l]; if (f > -100.f && f < Gap) { Gap = f + 170.f; Lead = 0; if (f < 260.f && C.V < .5f) { C.Dwell += Dt; if (C.Dwell > 7.f + 6.f * C.Seed) { C.Halted = l; C.Dwell = 0; } } } }
			Way += Len[l]; if (Nx < 0) { Gap = FMath::Min(Gap, Way + 150.f); break; }
			if (Junction[Nx] >= 0 && Junction[l] < 0)      // wait at the line until the junction is free and there is room behind it
			{
				bool Free = true; const int32 J = Junction[Nx], Out = NextFirst[Nx + 1] > NextFirst[Nx] ? NextLane[NextFirst[Nx]] : -1;
				if (Way < 1400.f) for (const FCar& O : Cars) if (O.Live && &O != &C)
				{
					if (Junction[O.Lane] == J && O.Lane != Nx && !(O.Prev == l)) Free = false;
					if (O.Lane == Out && O.S - Rides[O.Ride].Length < R.Length + 150.f && O.V < 2.f) Free = false;
					if (O.Next >= 0 && O.Lane != l && Junction[O.Next] == J && Junction[O.Lane] < 0 && Len[O.Lane] - O.S < 1100.f && Rank[O.Lane] < Rank[l] && O.V > 1.5f) Free = false;      // the bigger road goes first
				}
				if (!Free && C.Wait < 9.f + 5.f * C.Seed) { Hold = true; if (Way + 60.f < Gap) { Gap = Way + 60.f; Lead = 0; } break; }
			}
			const int32 a = NextFirst[Nx]; l = Nx; Nx = NextFirst[l + 1] > a ? NextLane[a] : -1;
		}
		auto Person = [&](const FVector& P) { const FVector Q = P - C.At; if (FMath::Abs(Q.Z) > 350.f) return false; const float a = FVector::DotProduct(Q, C.Dir), s = FMath::Abs(FVector::CrossProduct(C.Dir, Q).Z); if (a > 0 && a < 2600.f && s < 130.f + a * .03f) { const float g = a - R.Length * .5f - 40.f; if (g < Gap) { Gap = g; Lead = 0; return true; } } return false; };
		const bool Me = Person(ManAt); for (AActor* A : Folk) if (IsValid(A) && !A->IsHidden()) Person(A->GetActorLocation());
		float V0, V1; Point(C.Lane, C.S, &V0); Point(C.Lane, C.S + 900.f + C.V * 100.f, &V1); const float Goal = FMath::Max(1.5f, FMath::Min(V0, V1) * R.Pace * (.88f + .24f * C.Seed));
		const float A = R.Sort >= 3 ? .9f : R.Sort == 1 ? 1.9f : 1.5f, G = Gap * .01f - (R.Sort == 1 ? 1.0f : 1.6f), Close = C.V - Lead;      // metres
		float Move;
		if (G <= .05f) { C.V = 0; Move = 0; }
		else
		{
			const float Need = FMath::Max(0.f, C.V * 1.2f + C.V * Close / (2.f * FMath::Sqrt(A * 2.2f))), Acc = FMath::Max(-7.f, A * (1.f - FMath::Pow(C.V / Goal, 4.f) - FMath::Square(Need / FMath::Max(.1f, G))));
			const float v = FMath::Max(0.f, C.V + Acc * Dt); Move = FMath::Min((C.V + v) * .5f * Dt, G); C.V = v;
		}
		C.Wait = C.V < .3f && C.Dwell <= 0 ? C.Wait + Dt : FMath::Max(0.f, C.Wait - 3.f * Dt); C.S += Move * 100.f;
		if (Me && C.V < .3f && C.Wait > 1.6f && HornT <= 0 && HornSound) { HornT = 5.f + 6.f * Rnd.FRand(); UGameplayStatics::PlaySoundAtLocation(this, HornSound, C.At + FVector(0, 0, 80), .5f, R.Sort >= 3 ? .72f : .95f + .25f * C.Seed, 0.f, Fade); }
		while (C.Live && C.S >= Len[C.Lane])
		{
			if (C.Next < 0) { if (!Seen || D > 12000.f) { Remove(C); Moving--; } else { C.S = Len[C.Lane] - 1.f; C.V = 0; } break; }
			C.S -= Len[C.Lane]; C.Prev = C.Lane; C.Lane = C.Next; C.Next = Choose(C.Lane, R.Sort);
		}
		if (C.Live) Show(C, Dt);
	}
	HornT -= Dt;
	for (int32 r = 0; r < Bodies.Num(); r++) { if (Bodies[r]) Bodies[r]->MarkRenderStateDirty(); if (Panes[r]) Panes[r]->MarkRenderStateDirty(); if (Men[r]) Men[r]->MarkRenderStateDirty(); }
	Sound(Eye); Light(Eye, Look);
#if !UE_BUILD_SHIPPING
	static float Say = 0; Say -= Dt;
	if (Say <= 0) { Say = 4.f; int32 Still = 0, Long = 0, Touch = 0; float V = 0; for (int32 i = 0; i < Cars.Num(); i++) if (Cars[i].Live) { V += Cars[i].V; Still += Cars[i].V < .3f; Long += Cars[i].Wait > 12.f; for (int32 k = 0; k < i; k++) if (Cars[k].Live && FVector::Dist(Cars[i].At, Cars[k].At) < 170.f) Touch++; } UE_LOG(LogTemp, Display, TEXT("Traffic report: driving %d, mean speed %.1f m/s, standing %d, long %d, touching %d"), Moving, V / FMath::Max(1, Moving), Still, Long, Touch); }
#endif
}

void AMGTraffic::Sound(const FVector& Eye)
{
	for (int32 v = 0; v < Voices.Num(); v++)
	{
		const bool Bike = v >= 3; int32 c = VoiceOf[v]; auto Right = [&](int32 i) { const int32 q = Rides[Cars[i].Ride].Sort; return Cars[i].Live && Bike == (q == 1 || q == 2); };
		if (c >= 0 && (!Right(c) || FVector::Dist(Cars[c].At, Eye) > 5500.f)) c = -1;
		if (c < 0) { float Best = 4600.f; for (int32 i = 0; i < Cars.Num(); i++) if (Right(i) && !VoiceOf.Contains(i)) { const float d = FVector::Dist(Cars[i].At, Eye); if (d < Best) { Best = d; c = i; } } }
		if (c < 0) { if (VoiceOf[v] >= 0) Voices[v]->FadeOut(.4f, 0.f); VoiceOf[v] = -1; continue; }
		const FCar& C = Cars[c]; const int32 q = Rides[C.Ride].Sort; Voices[v]->SetWorldLocation(C.At + FVector(0, 0, 60)); Voices[v]->SetPitchMultiplier((q >= 3 ? .62f : q == 2 ? .8f : 1.f) * (.72f + .055f * C.V + .1f * C.Seed)); Voices[v]->SetVolumeMultiplier((q >= 3 ? .75f : .5f) * (.35f + .06f * C.V));
		if (VoiceOf[v] < 0 || !Voices[v]->IsPlaying()) Voices[v]->FadeIn(.5f, 1.f, C.Seed * 2.f); VoiceOf[v] = c;
	}
}

void AMGTraffic::Light(const FVector& Eye, const FVector& Look)
{
	for (int32 b = 0; b < Beams.Num(); b++)
	{
		int32 c = Dark > .6f ? BeamOf[b] : -1; auto Good = [&](int32 i, float R) { return Cars[i].Live && FVector::Dist(Cars[i].At, Eye) < R && FVector::DotProduct(Cars[i].At + Cars[i].Dir * 900.f - Eye, Look) > -800.f; };
		if (c >= 0 && !Good(c, 9000.f)) c = -1;
		if (c < 0 && Dark > .6f) { float Best = 7500.f; for (int32 i = 0; i < Cars.Num(); i++) if (Good(i, Best) && !BeamOf.Contains(i)) { Best = FVector::Dist(Cars[i].At, Eye); c = i; } }
		if ((c >= 0) != Beams[b]->IsVisible()) Beams[b]->SetVisibility(c >= 0);
		BeamOf[b] = c; if (c < 0) continue;
		const FCar& C = Cars[c]; Beams[b]->SetWorldLocationAndRotation(C.At + C.Dir * (Rides[C.Ride].Length * .5f + 12.f) + FVector(0, 0, 72), FRotator(C.Dir.Rotation().Pitch - 5.f, C.Dir.Rotation().Yaw, 0));
	}
}
