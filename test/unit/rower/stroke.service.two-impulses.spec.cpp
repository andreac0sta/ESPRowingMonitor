#include <fstream>
#include <vector>

#include "catch2/catch_test_macros.hpp"
#include "catch2/matchers/catch_matchers_floating_point.hpp"

#include "../include/Arduino.h"

#include "../../../src/rower/stroke.model.h"
#include "../../../src/rower/stroke.service.h"
#include "../../../src/utils/configuration.h"
#include "../../../src/utils/enums.h"
#include "../../../src/utils/settings.model.h"

using std::ifstream;
using std::vector;

#if ENABLE_RUNTIME_SETTINGS
// Delta times generated with test/e2e/sim/simdamper.py:
// 2 magnets with 3% asymmetry, 20 spm, drag factor 90 (40 s) -> 140 (40 s) -> 90 (40 s), flywheel inertia 0.1001.
// Without the per-revolution (paired) recovery regression R² stays below 0.90 because delta times alternate
// short/long, so drag is rejected at drag factor 90 and stays stuck at 140 after the change back.
TEST_CASE("StrokeService with 2 impulses per revolution and asymmetric magnets")
{
    ifstream deltaTimesStream("test/unit/rower/test-data/stroke.service.spec.twoImpulsesAsymmetric.txt");
    REQUIRE(deltaTimesStream.good());

    vector<unsigned long> deltaTimes;
    unsigned long deltaTimeTemp = 0;
    while (deltaTimesStream >> deltaTimeTemp)
    {
        deltaTimes.push_back(deltaTimeTemp);
    }
    REQUIRE(deltaTimes.size() > 1'000);

    const unsigned char impulsesPerRevolution = 2;
    const auto angularDisplacementPerImpulse = (2 * PI) / impulsesPerRevolution;

    StrokeService strokeService;
    strokeService.setup(
        RowerProfile::MachineSettings{
            .impulsesPerRevolution = impulsesPerRevolution,
            .flywheelInertia = 0.1001F,
            .concept2MagicNumber = 2.8F,
            .sprocketRadius = 1.4F,
        },
        RowerProfile::SensorSignalSettings{
            .rotationDebounceTimeMin = 10,
            .rowingStoppedThresholdPeriod = 7'000'000,
            .cyclicErrorAggressiveness = 0.0F,
        },
        RowerProfile::DragFactorSettings{
            .goodnessOfFitThreshold = 0.90F,
            .maxDragFactorRecoveryPeriod = 6'000'000,
            .lowerDragFactorThreshold = 75e-6F,
            .upperDragFactorThreshold = 250e-6F,
            .dragCoefficientsArrayLength = 1,
        },
        RowerProfile::StrokePhaseDetectionSettings{
            .strokeDetectionType = StrokeDetectionType::Torque,
            .minimumPoweredTorque = 0.0F,
            .minimumDragTorque = 0.07F,
            .minimumRecoverySlope = 0.0F,
            .minimumRecoveryTime = 800'000,
            .minimumDriveTime = 400'000,
            .impulseDataArrayLength = 6,
            .driveHandleForcesMaxCapacity = 30,
        });

    // drag shown at the end of each 40 s damper phase
    const vector<unsigned long> checkpoints{38'000'000, 78'000'000, 118'000'000};
    vector<Configurations::precision> dragAtCheckpoint;

    auto rawImpulseCount = 0UL;
    auto totalTime = 0UL;
    Configurations::precision totalAngularDisplacement = 0.0;
    for (const auto &deltaTime : deltaTimes)
    {
        totalAngularDisplacement += angularDisplacementPerImpulse;
        totalTime += deltaTime;
        rawImpulseCount++;
        const RowingDataModels::FlywheelData data{
            .rawImpulseCount = rawImpulseCount,
            .deltaTime = deltaTime,
            .totalTime = totalTime,
            .totalAngularDisplacement = totalAngularDisplacement,
            .cleanImpulseTime = totalTime,
            .rawImpulseTime = totalTime,
        };
        strokeService.processData(data);

        if (dragAtCheckpoint.size() < checkpoints.size() && totalTime >= checkpoints[dragAtCheckpoint.size()])
        {
            dragAtCheckpoint.push_back(strokeService.getData().dragCoefficient);
        }
    }

    REQUIRE(dragAtCheckpoint.size() == checkpoints.size());

    SECTION("detect strokes")
    {
        CHECK(strokeService.getData().strokeCount >= 38);
    }

    SECTION("accept drag factor at low damper despite magnet asymmetry")
    {
        CHECK_THAT(dragAtCheckpoint[0], Catch::Matchers::WithinRel(90e-6, 0.03));
    }

    SECTION("follow damper increase")
    {
        CHECK_THAT(dragAtCheckpoint[1], Catch::Matchers::WithinRel(140e-6, 0.03));
    }

    SECTION("follow damper decrease instead of staying at the previous value")
    {
        CHECK_THAT(dragAtCheckpoint[2], Catch::Matchers::WithinRel(90e-6, 0.03));
    }
}
#endif
