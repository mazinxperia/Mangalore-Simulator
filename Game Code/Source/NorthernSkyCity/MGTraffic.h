// Moving traffic of the city. The lanes are made by Tools/Mangalore/build/a140_lanes.py and written into the actor by c4_life.py.
// One pool of vehicles lives round the camera; every vehicle follows a lane, keeps its distance (Intelligent Driver Model), waits at junctions, stops for people; buses halt at the shelters.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "MGTraffic.generated.h"
class UInstancedStaticMeshComponent; class UStaticMesh; class USoundBase; class UAudioComponent; class USoundAttenuation; class USpotLightComponent; class UMaterialParameterCollection;

USTRUCT(BlueprintType)
struct FMGRide
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = MG) TObjectPtr<UStaticMesh> Body = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = MG) TObjectPtr<UStaticMesh> Glass = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = MG) TObjectPtr<UStaticMesh> Driver = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = MG) FVector DriverAt = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = MG) float Length = 400.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = MG) float Pace = 1.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = MG) int32 Count = 1;      // how many of them are in the pool
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = MG) int32 Sort = 0;       // 0 car, 1 two wheels, 2 auto, 3 bus, 4 lorry
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = MG) TArray<FLinearColor> Paint;
};

UCLASS()
class NORTHERNSKYCITY_API AMGTraffic : public AActor
{
	GENERATED_BODY()
public:
	AMGTraffic();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Lanes) TArray<FVector> Pts;         // cm
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Lanes) TArray<float> PtSpeed;       // m/s
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Lanes) TArray<int32> First;         // first point of every lane, one more at the end
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Lanes) TArray<int32> NextFirst;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Lanes) TArray<int32> NextLane;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Lanes) TArray<int32> Junction;      // -1 = plain lane, else the number of the junction it crosses
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Lanes) TArray<int32> Rank;          // road class 0 trunk .. 7
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Lanes) TArray<float> StopAt;        // cm along the lane, -1 none
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Rides) TArray<FMGRide> Rides;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Rides) TObjectPtr<USoundBase> EngineSound = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Rides) TObjectPtr<USoundBase> BikeSound = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Rides) TObjectPtr<USoundBase> HornSound = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Rides) TObjectPtr<UMaterialParameterCollection> Numbers = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Rides) float BeamPower = 260.f;
	UPROPERTY(BlueprintReadOnly, Category = State) int32 Moving = 0;
private:
	struct FCar { int32 Ride = 0, Slot = 0, Lane = -1, Next = -1, Prev = -1, Halted = -1; float S = 0, V = 0, Wait = 0, Dwell = 0, Lean = 0, Seed = 0; bool Live = false, Fresh = false, Go = false; FVector At = FVector::ZeroVector, Dir = FVector::ForwardVector; };
	TArray<FCar> Cars; TArray<float> Along, Len; TMap<FIntPoint, TArray<int32>> Cells; FRandomStream Rnd; float SetT = 0, HornT = 0; int32 Want = 30;
	UPROPERTY(Transient) TArray<TObjectPtr<UInstancedStaticMeshComponent>> Bodies;
	UPROPERTY(Transient) TArray<TObjectPtr<UInstancedStaticMeshComponent>> Panes;
	UPROPERTY(Transient) TArray<TObjectPtr<UInstancedStaticMeshComponent>> Men;
	UPROPERTY(Transient) TArray<TObjectPtr<UAudioComponent>> Voices;
	UPROPERTY(Transient) TArray<TObjectPtr<AActor>> Folk;
	UPROPERTY(Transient) TObjectPtr<USoundAttenuation> Fade;
	UPROPERTY(Transient) TArray<TObjectPtr<USpotLightComponent>> Beams;
	TArray<int32> VoiceOf, BeamOf; float Dark = 0;
	UInstancedStaticMeshComponent* Make(UStaticMesh* M, int32 N, int32 Data, bool Shadow, float Far);
	FVector Point(int32 Lane, float S, float* Speed = nullptr) const;
	int32 Choose(int32 Lane, int32 Sort);
	bool Place(const FVector& Eye, const FVector& Look, const FVector& Man);
	void Remove(FCar& C);
	void Show(FCar& C, float Dt);
	void Sound(const FVector& Eye);
	void Light(const FVector& Eye, const FVector& Look);
};
