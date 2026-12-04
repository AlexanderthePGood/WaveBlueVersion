#include "global.h"
#include "battle_setup.h"
#include "event_data.h"
#include "gym_leader_rematch.h"
#include "vs_seeker.h"
#include "test/test.h"

// Alexandrite FireRed: Kanto gym leader rematch schedule (see src/gym_leader_rematch.c).
#if IS_FRLG

#define BEAT(trainer)   FlagSet(TRAINER_FLAGS_START + (trainer))

static void ResetKantoRematchState(void)
{
    u32 i, j;
    for (i = REMATCH_ROXANNE; i <= REMATCH_JUAN; i++)
        for (j = 0; j < REMATCHES_COUNT; j++)
            FlagClear(TRAINER_FLAGS_START + gRematchTable[i].trainerIds[j]);
    FlagClear(FLAG_SYS_GAME_CLEAR);
    FlagClear(FLAG_BADGE03_GET);
    FlagClear(FLAG_BADGE04_GET);
    FlagClear(FLAG_BADGE08_GET);
    FlagClear(FLAG_FOUGHT_ZAPDOS);
    FlagClear(FLAG_HIDE_POKEMON_MANSION_B1F_SECRET_KEY);
    FlagClear(FLAG_BEAT_ALL_KANTO_2ND_REMATCHES);
    FlagClear(TRAINER_FLAGS_START + TRAINER_RIVAL_ROUTE22_LATE_SQUIRTLE);
    VarSet(VAR_MAP_SCENE_ONE_ISLAND_POKEMON_CENTER_1F, 0);
}

TEST("Kanto rematch: Kanto leaders sit in the Hoenn leader slots of the rematch table")
{
    EXPECT_EQ(gRematchTable[REMATCH_ROXANNE].trainerIds[0], TRAINER_LEADER_BROCK);
    EXPECT_EQ(gRematchTable[REMATCH_ROXANNE].trainerIds[4], TRAINER_LEADER_BROCK_5);
    EXPECT_EQ(gRematchTable[REMATCH_JUAN].trainerIds[0], TRAINER_LEADER_GIOVANNI);
}

TEST("Kanto rematch: Brock's 1st rematch opens with badge 3, only after his gym battle")
{
    ResetKantoRematchState();
    EXPECT_EQ(GetKantoGymLeaderRematchTrainer(REMATCH_ROXANNE), TRAINER_NONE);
    BEAT(TRAINER_LEADER_BROCK);
    EXPECT_EQ(GetKantoGymLeaderRematchTrainer(REMATCH_ROXANNE), TRAINER_NONE);
    FlagSet(FLAG_BADGE03_GET);
    EXPECT_EQ(GetKantoGymLeaderRematchTrainer(REMATCH_ROXANNE), TRAINER_LEADER_BROCK_2);
    EXPECT_EQ(GetRematchTrainerIdVSSeeker(TRAINER_LEADER_BROCK), TRAINER_LEADER_BROCK_2);
    BEAT(TRAINER_LEADER_BROCK_2);
    EXPECT_EQ(GetKantoGymLeaderRematchTrainer(REMATCH_ROXANNE), TRAINER_NONE);
}

TEST("Kanto rematch: Story unlocks for the other 1st rematches")
{
    ResetKantoRematchState();
    BEAT(TRAINER_LEADER_LT_SURGE);
    BEAT(TRAINER_LEADER_ERIKA);
    BEAT(TRAINER_LEADER_SABRINA);
    BEAT(TRAINER_LEADER_GIOVANNI);
    EXPECT_EQ(GetKantoGymLeaderRematchTrainer(REMATCH_WATTSON), TRAINER_NONE);
    FlagSet(FLAG_FOUGHT_ZAPDOS);
    EXPECT_EQ(GetKantoGymLeaderRematchTrainer(REMATCH_WATTSON), TRAINER_LEADER_LT_SURGE_2);
    EXPECT_EQ(GetKantoGymLeaderRematchTrainer(REMATCH_FLANNERY), TRAINER_NONE);
    FlagSet(FLAG_HIDE_POKEMON_MANSION_B1F_SECRET_KEY);
    EXPECT_EQ(GetKantoGymLeaderRematchTrainer(REMATCH_FLANNERY), TRAINER_LEADER_ERIKA_2);
    EXPECT_EQ(GetKantoGymLeaderRematchTrainer(REMATCH_WINONA), TRAINER_NONE);
    BEAT(TRAINER_RIVAL_ROUTE22_LATE_SQUIRTLE);
    EXPECT_EQ(GetKantoGymLeaderRematchTrainer(REMATCH_WINONA), TRAINER_LEADER_SABRINA_2);
    FlagSet(FLAG_BADGE08_GET);
    EXPECT_EQ(GetKantoGymLeaderRematchTrainer(REMATCH_JUAN), TRAINER_NONE); // Giovanni: none, as Juan
}

TEST("Kanto rematch: Postgame tiers: Hall of Fame, then Celio, then all 3rd rematches")
{
    u32 i;
    ResetKantoRematchState();
    for (i = REMATCH_ROXANNE; i <= REMATCH_JUAN; i++)
        BEAT(gRematchTable[i].trainerIds[0]);
    FlagSet(FLAG_BADGE03_GET);
    FlagSet(FLAG_SYS_GAME_CLEAR);
    // The unplayed 1st rematch is skipped.
    EXPECT_EQ(GetKantoGymLeaderRematchTrainer(REMATCH_ROXANNE), TRAINER_LEADER_BROCK_3);
    EXPECT_EQ(GetKantoGymLeaderRematchTrainer(REMATCH_JUAN), TRAINER_LEADER_GIOVANNI_3);
    BEAT(TRAINER_LEADER_BROCK_3);
    EXPECT_EQ(GetKantoGymLeaderRematchTrainer(REMATCH_ROXANNE), TRAINER_NONE);
    VarSet(VAR_MAP_SCENE_ONE_ISLAND_POKEMON_CENTER_1F, 6);
    EXPECT_EQ(GetKantoGymLeaderRematchTrainer(REMATCH_ROXANNE), TRAINER_LEADER_BROCK_4);
    BEAT(TRAINER_LEADER_BROCK_4);
    EXPECT_EQ(GetKantoGymLeaderRematchTrainer(REMATCH_ROXANNE), TRAINER_NONE);
    for (i = REMATCH_ROXANNE; i <= REMATCH_JUAN; i++)
        BEAT(gRematchTable[i].trainerIds[3]);
    EXPECT_EQ(GetKantoGymLeaderRematchTrainer(REMATCH_ROXANNE), TRAINER_LEADER_BROCK_5);
    BEAT(TRAINER_LEADER_BROCK_5);
    EXPECT_EQ(GetKantoGymLeaderRematchTrainer(REMATCH_ROXANNE), TRAINER_LEADER_BROCK_5); // repeatable
}

TEST("Kanto rematch: Beat-all flag needs every leader's 2nd rematch")
{
    u32 i;
    ResetKantoRematchState();
    for (i = REMATCH_ROXANNE; i < REMATCH_JUAN; i++)
        BEAT(gRematchTable[i].trainerIds[2]);
    EXPECT(!CheckBeatAllKanto2ndRematches());
    BEAT(TRAINER_LEADER_GIOVANNI_3);
    EXPECT(CheckBeatAllKanto2ndRematches());
}

TEST("Kanto rematch: Regular Kanto trainers get no VS Seeker rematch")
{
    ResetKantoRematchState();
    BEAT(TRAINER_YOUNGSTER_BEN);
    EXPECT_EQ(GetRematchTrainerIdVSSeeker(TRAINER_YOUNGSTER_BEN), 0);
}

#endif // IS_FRLG
