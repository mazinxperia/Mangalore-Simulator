// Free camera. F6 = fly / come back, W A S D + mouse, Space up, Ctrl down, Shift fast, Alt slow, wheel = speed, F7 = hide everything on the screen. The man stays where he was.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "MGFlyCam.generated.h"
class UCameraComponent; class UUserWidget;
UCLASS()
class NORTHERNSKYCITY_API AMGFlyCam : public AActor
{
	GENERATED_BODY()
public:
	AMGFlyCam();
	virtual void Tick(float Dt) override;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = Fly) TObjectPtr<UCameraComponent> Eye;
	UPROPERTY(BlueprintReadOnly, Category = Fly) bool Flying = false;
	UFUNCTION() void FlyTest(float X, float Y, float Z, float Pitch, float Yaw);      // for tests: fly there, a second call comes back
private:
	void Start(APlayerController* PC); void Stop(APlayerController* PC); void Clean(bool On);
	UPROPERTY(Transient) TArray<TObjectPtr<UUserWidget>> Hid;
	FVector Speed = FVector::ZeroVector; float Base = 900.f, Back = -1.f; bool Empty = false; FRotator Look = FRotator::ZeroRotator;
};
