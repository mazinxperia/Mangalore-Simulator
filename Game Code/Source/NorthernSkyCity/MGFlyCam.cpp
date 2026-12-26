#include "MGFlyCam.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Blueprint/UserWidget.h"
#include "Blueprint/WidgetBlueprintLibrary.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"

AMGFlyCam::AMGFlyCam() { PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.TickGroup = TG_PostPhysics; RootComponent = Eye = CreateDefaultSubobject<UCameraComponent>(TEXT("Eye")); Eye->bUsePawnControlRotation = false; Eye->bConstrainAspectRatio = false; }

void AMGFlyCam::Clean(bool On)
{
	if (On) { TArray<UUserWidget*> W; UWidgetBlueprintLibrary::GetAllWidgetsOfClass(this, W, UUserWidget::StaticClass(), true); for (UUserWidget* w : W) if (w && w->GetRenderOpacity() > 0) { Hid.Add(w); w->SetRenderOpacity(0.f); } }
	else { for (UUserWidget* w : Hid) if (IsValid(w)) w->SetRenderOpacity(1.f); Hid.Empty(); }
	Empty = On;
}

void AMGFlyCam::Start(APlayerController* PC)
{
	ACharacter* C = Cast<ACharacter>(PC->GetPawn()); if (!C || !C->GetCharacterMovement() || !C->GetCharacterMovement()->IsMovingOnGround()) return;
	const APlayerCameraManager* M = PC->PlayerCameraManager; Look = M->GetCameraRotation(); Look.Roll = 0; SetActorLocationAndRotation(M->GetCameraLocation(), Look); Eye->SetFieldOfView(M->GetFOVAngle());
	Speed = FVector::ZeroVector; C->GetCharacterMovement()->StopMovementImmediately(); C->GetCharacterMovement()->DisableMovement(); C->DisableInput(PC); PC->SetViewTargetWithBlend(this, .12f); Flying = true;
}

void AMGFlyCam::Stop(APlayerController* PC)
{
	APawn* P = PC->GetPawn(); if (Empty) Clean(false);
	Flying = false; Back = P && FVector::Dist(P->GetActorLocation(), GetActorLocation()) > 12000.f ? 3.f : .3f;
	if (Back > 1.f) PC->PlayerCameraManager->StartCameraFade(1.f, 1.f, Back, FLinearColor::Black, true, true);
	if (P) PC->SetViewTargetWithBlend(P, Back > 1.f ? 0.f : .2f);
}

void AMGFlyCam::Tick(float Dt)
{
	Super::Tick(Dt);
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0); if (!PC || !PC->PlayerCameraManager) return;
	if (Back >= 0)      // the squares round the man load again, then he may move
	{
		Back -= Dt; if (Back >= 0) return;
		if (ACharacter* C = Cast<ACharacter>(PC->GetPawn())) { C->GetCharacterMovement()->SetMovementMode(MOVE_Walking); C->EnableInput(PC); }
		PC->PlayerCameraManager->StopCameraFade(); PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, .4f, FLinearColor::Black, true, false); return;
	}
	if (PC->bShowMouseCursor) return;
	if (PC->WasInputKeyJustPressed(EKeys::F6)) { Flying ? Stop(PC) : Start(PC); return; }
	if (PC->WasInputKeyJustPressed(EKeys::F7)) Clean(!Empty);
	if (!Flying) return;
	Dt = FMath::Min(Dt, .1f); float X = 0, Y = 0; PC->GetInputMouseDelta(X, Y); Look.Yaw += X * 2.2f; Look.Pitch = FMath::Clamp(Look.Pitch + Y * 2.2f, -89.f, 89.f);
	if (PC->WasInputKeyJustPressed(EKeys::MouseScrollUp)) Base = FMath::Min(Base * 1.25f, 4000.f);
	if (PC->WasInputKeyJustPressed(EKeys::MouseScrollDown)) Base = FMath::Max(Base / 1.25f, 100.f);
	auto K = [&](const FKey& A, const FKey& B) { return (PC->IsInputKeyDown(A) ? 1.f : 0.f) - (PC->IsInputKeyDown(B) ? 1.f : 0.f); };
	const FVector F = Look.Vector(), R = FRotationMatrix(FRotator(0, Look.Yaw, 0)).GetUnitAxis(EAxis::Y);
	const FVector Wish = (F * K(EKeys::W, EKeys::S) + R * K(EKeys::D, EKeys::A) + FVector::UpVector * K(EKeys::SpaceBar, EKeys::LeftControl)).GetClampedToMaxSize(1.f) * FMath::Min(Base * (PC->IsInputKeyDown(EKeys::LeftShift) ? 3.f : 1.f) * (PC->IsInputKeyDown(EKeys::LeftAlt) ? .25f : 1.f), 4000.f);
	Speed += (Wish - Speed) * (1.f - FMath::Exp(-Dt / .14f)); FVector P = GetActorLocation(); FHitResult H; FCollisionQueryParams Q(SCENE_QUERY_STAT(MGFly), false, this); if (PC->GetPawn()) Q.AddIgnoredActor(PC->GetPawn()); FVector D = Speed * Dt;
	for (int32 i = 0; i < 2 && !D.IsNearlyZero(); i++) { if (GetWorld()->SweepSingleByChannel(H, P, P + D, FQuat::Identity, ECC_Camera, FCollisionShape::MakeSphere(18.f), Q) && !H.bStartPenetrating) { P += D * FMath::Max(0.f, H.Time - .02f); D = FVector::VectorPlaneProject(D * (1.f - H.Time), H.Normal); } else { P += D; break; } }
	P.X = FMath::Clamp(P.X, -505000.0, 505000.0); P.Y = FMath::Clamp(P.Y, -505000.0, 505000.0); P.Z = FMath::Clamp(P.Z, -3000.0, 45000.0); SetActorLocationAndRotation(P, Look);
}

void AMGFlyCam::FlyTest(float X, float Y, float Z, float Pitch, float Yaw)
{
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0); if (!PC) return;
	if (Flying) Stop(PC); else { Start(PC); if (Flying) { Look = FRotator(Pitch, Yaw, 0); SetActorLocationAndRotation(FVector(X, Y, Z), Look); } }
	UE_LOG(LogTemp, Display, TEXT("Fly test: flying %d, man at %s"), Flying ? 1 : 0, PC->GetPawn() ? *PC->GetPawn()->GetActorLocation().ToCompactString() : TEXT("none"));
}
