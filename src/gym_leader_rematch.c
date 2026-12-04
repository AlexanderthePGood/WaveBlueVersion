#include "global.h"
#include "random.h"
#include "event_data.h"
#include "battle_setup.h"
#include "gym_leader_rematch.h"

#if FREE_MATCH_CALL == FALSE && !IS_FRLG // Hoenn gym leader rematches (Emerald Legacy)
static s32 GetRematchIndex(u32 trainerIdx);
bool32 AllFourthFightsCompleted(void);
static void TryReleaseBirds(void);

static const u16 GymLeaderRematches_AfterNewMauville[] = {
    REMATCH_ROXANNE,
    REMATCH_BRAWLY,
    REMATCH_WATTSON,
    REMATCH_FLANNERY,
    REMATCH_NORMAN,
    REMATCH_WINONA,
    REMATCH_TATE_AND_LIZA,
    REMATCH_JUAN
};

static const u16 GymLeaderRematchesTrainers[] = {
    TRAINER_ROXANNE_1,
    TRAINER_BRAWLY_1,
    TRAINER_WATTSON_1,
    TRAINER_FLANNERY_1,
    TRAINER_NORMAN_1,
    TRAINER_WINONA_1,
    TRAINER_TATE_AND_LIZA_1,
    TRAINER_JUAN_1
};

void UpdateGymLeaderRematch(void)
{
    u32 i;
    s32 rematchIndex;
    s32 tableId;
    bool32 hasUnlockedAnyRematches = FALSE;

    // Loop through all gym leaders and check conditions for each rematch stage
    for (i = 0; i < ARRAY_COUNT(GymLeaderRematches_AfterNewMauville); i++)
    {
        u16 trainerIdx = GymLeaderRematches_AfterNewMauville[i];
        u16 trainerIdx2 = GymLeaderRematchesTrainers[i];
        rematchIndex = GetRematchIndex(trainerIdx);
        tableId = FirstBattleTrainerIdToRematchTableId(gRematchTable, trainerIdx2);

        if (tableId != -1 && tableId < MAX_REMATCH_ENTRIES)
        {
            if (rematchIndex == 1) // 2nd fight
            {
                // Check specific event flag for each trainer
                if (trainerIdx == REMATCH_ROXANNE && FlagGet(FLAG_REMATCH_READY_ROXANNE) && !HasTrainerBeenFought(TRAINER_ROXANNE_2))
                    gSaveBlock1Ptr->trainerRematches[tableId] = 1; // Set to 1 or any positive value to enable rematch
                else if (trainerIdx == REMATCH_BRAWLY && FlagGet(FLAG_REMATCH_READY_BRAWLY) && !HasTrainerBeenFought(TRAINER_BRAWLY_2) && HasTrainerBeenFought(TRAINER_BRAWLY_1))
                    gSaveBlock1Ptr->trainerRematches[tableId] = 1;
                else if (trainerIdx == REMATCH_WATTSON && FlagGet(FLAG_WATTSON_REMATCH_AVAILABLE) && !HasTrainerBeenFought(TRAINER_WATTSON_2))
                    gSaveBlock1Ptr->trainerRematches[tableId] = 1;
                else if (trainerIdx == REMATCH_FLANNERY && FlagGet(FLAG_REMATCH_READY_FLANNERY) && !HasTrainerBeenFought(TRAINER_FLANNERY_2))
                    gSaveBlock1Ptr->trainerRematches[tableId] = 1;
                else if (trainerIdx == REMATCH_NORMAN && FlagGet(FLAG_REMATCH_READY_NORMAN) && !HasTrainerBeenFought(TRAINER_NORMAN_2))
                    gSaveBlock1Ptr->trainerRematches[tableId] = 1;
                else if (trainerIdx == REMATCH_WINONA && FlagGet(FLAG_REMATCH_READY_WINONA) && !HasTrainerBeenFought(TRAINER_WINONA_2))
                    gSaveBlock1Ptr->trainerRematches[tableId] = 1;
                else if (trainerIdx == REMATCH_TATE_AND_LIZA && FlagGet(FLAG_REMATCH_READY_TATEANDLIZA) && !HasTrainerBeenFought(TRAINER_TATE_AND_LIZA_2))
                    gSaveBlock1Ptr->trainerRematches[tableId] = 1;
                // else if (trainerIdx == REMATCH_JUAN && FlagGet(FLAG_REMATCH_READY_JUAN) && !HasTrainerBeenFought(TRAINER_JUAN_2)) Juan 2 isn't accessible
                //     gSaveBlock1Ptr->trainerRematches[tableId] = 1;
            }
            else if ((rematchIndex == 2) && FlagGet(FLAG_SYS_GAME_CLEAR)) // 3rd fight
            {
                if (trainerIdx == REMATCH_ROXANNE && !HasTrainerBeenFought(TRAINER_ROXANNE_3) && HasTrainerBeenFought(TRAINER_ROXANNE_2))
                    gSaveBlock1Ptr->trainerRematches[tableId] = 1;
                else if (trainerIdx == REMATCH_BRAWLY && !HasTrainerBeenFought(TRAINER_BRAWLY_3) && HasTrainerBeenFought(TRAINER_BRAWLY_2))
                    gSaveBlock1Ptr->trainerRematches[tableId] = 1;
                else if (trainerIdx == REMATCH_WATTSON && !HasTrainerBeenFought(TRAINER_WATTSON_3) && HasTrainerBeenFought(TRAINER_WATTSON_2) && FlagGet(FLAG_WATTSON_REMATCH_AVAILABLE))
                    gSaveBlock1Ptr->trainerRematches[tableId] = 1;
                else if (trainerIdx == REMATCH_FLANNERY && !HasTrainerBeenFought(TRAINER_FLANNERY_3) && HasTrainerBeenFought(TRAINER_FLANNERY_2))
                    gSaveBlock1Ptr->trainerRematches[tableId] = 1;
                else if (trainerIdx == REMATCH_NORMAN && !HasTrainerBeenFought(TRAINER_NORMAN_3) && HasTrainerBeenFought(TRAINER_NORMAN_2))
                    gSaveBlock1Ptr->trainerRematches[tableId] = 1;
                else if (trainerIdx == REMATCH_WINONA && !HasTrainerBeenFought(TRAINER_WINONA_3) && HasTrainerBeenFought(TRAINER_WINONA_2))
                    gSaveBlock1Ptr->trainerRematches[tableId] = 1;
                else if (trainerIdx == REMATCH_TATE_AND_LIZA && !HasTrainerBeenFought(TRAINER_TATE_AND_LIZA_3) && HasTrainerBeenFought(TRAINER_TATE_AND_LIZA_2))
                    gSaveBlock1Ptr->trainerRematches[tableId] = 1;
                else if (trainerIdx == REMATCH_JUAN && !HasTrainerBeenFought(TRAINER_JUAN_3) && HasTrainerBeenFought(TRAINER_JUAN_2))
                    gSaveBlock1Ptr->trainerRematches[tableId] = 1;
            }
            else if ((rematchIndex == 3) && FlagGet(FLAG_COLLECTED_ALL_SILVER_SYMBOLS)) // 4th fight
            {
                if (trainerIdx == REMATCH_ROXANNE && !HasTrainerBeenFought(TRAINER_ROXANNE_4) && HasTrainerBeenFought(TRAINER_ROXANNE_3))
                    gSaveBlock1Ptr->trainerRematches[tableId] = 1;
                else if (trainerIdx == REMATCH_BRAWLY && !HasTrainerBeenFought(TRAINER_BRAWLY_4) && HasTrainerBeenFought(TRAINER_BRAWLY_3))
                    gSaveBlock1Ptr->trainerRematches[tableId] = 1;
                else if (trainerIdx == REMATCH_WATTSON && !HasTrainerBeenFought(TRAINER_WATTSON_4) && HasTrainerBeenFought(TRAINER_WATTSON_3))
                    gSaveBlock1Ptr->trainerRematches[tableId] = 1;
                else if (trainerIdx == REMATCH_FLANNERY && !HasTrainerBeenFought(TRAINER_FLANNERY_4) && HasTrainerBeenFought(TRAINER_FLANNERY_3))
                    gSaveBlock1Ptr->trainerRematches[tableId] = 1;
                else if (trainerIdx == REMATCH_NORMAN && !HasTrainerBeenFought(TRAINER_NORMAN_4) && HasTrainerBeenFought(TRAINER_NORMAN_3))
                    gSaveBlock1Ptr->trainerRematches[tableId] = 1;
                else if (trainerIdx == REMATCH_WINONA && !HasTrainerBeenFought(TRAINER_WINONA_4) && HasTrainerBeenFought(TRAINER_WINONA_3))
                    gSaveBlock1Ptr->trainerRematches[tableId] = 1;
                else if (trainerIdx == REMATCH_TATE_AND_LIZA && !HasTrainerBeenFought(TRAINER_TATE_AND_LIZA_4) && HasTrainerBeenFought(TRAINER_TATE_AND_LIZA_3))
                    gSaveBlock1Ptr->trainerRematches[tableId] = 1;
                else if (trainerIdx == REMATCH_JUAN && !HasTrainerBeenFought(TRAINER_JUAN_4) && HasTrainerBeenFought(TRAINER_JUAN_3))
                    gSaveBlock1Ptr->trainerRematches[tableId] = 1;
                gSaveBlock1Ptr->trainerRematches[tableId] = 1;
            }
            else if ((rematchIndex == 4) && AllFourthFightsCompleted())
            {
                gSaveBlock1Ptr->trainerRematches[tableId] = 1;
            }
        }
    }
    TryReleaseBirds();
}

// Function to check if all 4th fights are completed
bool32 AllFourthFightsCompleted(void)
{
    return (HasTrainerBeenFought(TRAINER_ROXANNE_4) &&
            HasTrainerBeenFought(TRAINER_BRAWLY_4) &&
            HasTrainerBeenFought(TRAINER_FLANNERY_4) &&
            HasTrainerBeenFought(TRAINER_NORMAN_4) &&
            HasTrainerBeenFought(TRAINER_WINONA_4) &&
            HasTrainerBeenFought(TRAINER_TATE_AND_LIZA_4) &&
            HasTrainerBeenFought(TRAINER_JUAN_4) &&
            HasTrainerBeenFought(TRAINER_WATTSON_4));
}

// Release the birds if all 3rd gym leader fights are completed
static void TryReleaseBirds(void)
{
    if (HasTrainerBeenFought(TRAINER_ROXANNE_3) &&
        HasTrainerBeenFought(TRAINER_BRAWLY_3) &&
        HasTrainerBeenFought(TRAINER_WATTSON_3) &&
        HasTrainerBeenFought(TRAINER_FLANNERY_3) &&
        HasTrainerBeenFought(TRAINER_NORMAN_3) &&
        HasTrainerBeenFought(TRAINER_WINONA_3) &&
        HasTrainerBeenFought(TRAINER_TATE_AND_LIZA_3) &&
        HasTrainerBeenFought(TRAINER_JUAN_3))
    {
        FlagSet(FLAG_BEAT_ALL_3RD_REMATCHES);
        if (!(FlagGet(FLAG_DEFEATED_ZAPDOS) || FlagGet(FLAG_CAUGHT_ZAPDOS)))
        {
            FlagClear(FLAG_HIDE_ZAPDOS);
        }
        if (!(FlagGet(FLAG_DEFEATED_ARTICUNO) || FlagGet(FLAG_CAUGHT_ARTICUNO)))
        {
            FlagClear(FLAG_HIDE_ARTICUNO);
        }
        if (!(FlagGet(FLAG_DEFEATED_MOLTRES) || FlagGet(FLAG_CAUGHT_MOLTRES)))
        {
            FlagClear(FLAG_HIDE_MOLTRES);
        }
    }
}

static s32 GetRematchIndex(u32 trainerIdx)
{
    s32 i;
    for (i = 0; i < 5; i++)
    {
        if (!HasTrainerBeenFought(gRematchTable[trainerIdx].trainerIds[i]))
        {
            return i;
        }
    }
    return 5;
}
#else
void UpdateGymLeaderRematch(void) {}
#endif //FREE_MATCH_CALL

s32 GetCurrentGymLeaderRematchLevel(void)
{
    u32 i, j;
    u32 maxLevel = REMATCHES_COUNT;
    if (!FlagGet(FLAG_SYS_GAME_CLEAR))
        return 0;
    for (i = REMATCH_SPECIAL_TRAINER_START; i < REMATCH_ELITE_FOUR_ENTRIES; i++)
    {
        for (j = 0; j < REMATCHES_COUNT; j++)
        {
            if (!HasTrainerBeenFought(gRematchTable[i].trainerIds[j]))
                break;
        }
        if (maxLevel > j)
            j = maxLevel;
    }
    return maxLevel;
}

#if IS_FRLG
// Alexandrite FireRed: Kanto gym leader rematches, modelled on Emerald Legacy's Hoenn schedule.
// The leaders sit in the Hoenn leader slots of gRematchTable (see battle_setup.c), and
// trainerIds[0..4] are the gym battle and the 1st..4th rematch.
//
//   1st rematch: a story point per leader (below), before the Hall of Fame only.
//   2nd rematch: Hall of Fame. Any unplayed 1st rematch is skipped.
//   3rd rematch: Sapphire delivered to Celio (the end of the Sevii Islands story).
//   4th rematch: every leader's 3rd rematch beaten. Repeatable forever.

#define KANTO_LEADER_COUNT (REMATCH_JUAN - REMATCH_ROXANNE + 1)

static bool32 HasBeatenRoute22LateRival(void)
{
    return HasTrainerBeenFought(TRAINER_RIVAL_ROUTE22_LATE_SQUIRTLE)
        || HasTrainerBeenFought(TRAINER_RIVAL_ROUTE22_LATE_BULBASAUR)
        || HasTrainerBeenFought(TRAINER_RIVAL_ROUTE22_LATE_CHARMANDER);
}

static bool32 IsKantoFirstRematchUnlocked(u32 tableId)
{
    switch (tableId)
    {
    case REMATCH_ROXANNE:       // Brock: badge 3 (Lt. Surge)
        return FlagGet(FLAG_BADGE03_GET);
    case REMATCH_BRAWLY:        // Misty: badge 4 (Erika)
        return FlagGet(FLAG_BADGE04_GET);
    case REMATCH_WATTSON:       // Lt. Surge: Zapdos beaten or caught in the Power Plant
        return FlagGet(FLAG_FOUGHT_ZAPDOS);
    case REMATCH_FLANNERY:      // Erika: Secret Key picked up in the Pokemon Mansion
        return FlagGet(FLAG_HIDE_POKEMON_MANSION_B1F_SECRET_KEY);
    case REMATCH_NORMAN:        // Koga: badge 8 (Giovanni)
        return FlagGet(FLAG_BADGE08_GET);
    case REMATCH_WINONA:        // Sabrina: rival beaten on Route 22 after badge 8
    case REMATCH_TATE_AND_LIZA: // Blaine: same
        return HasBeatenRoute22LateRival();
    default:                    // Giovanni: no 1st rematch, as Juan in Legacy
        return FALSE;
    }
}

static bool32 HasBeatenAllKantoRematchesOfTier(u32 tier)
{
    u32 i;
    for (i = REMATCH_ROXANNE; i <= REMATCH_JUAN; i++)
    {
        if (!HasTrainerBeenFought(gRematchTable[i].trainerIds[tier]))
            return FALSE;
    }
    return TRUE;
}

// The team the leader would use if challenged now, or TRAINER_NONE if no rematch is open.
u16 GetKantoGymLeaderRematchTrainer(u32 tableId)
{
    const u16 *ids;

    if (tableId < REMATCH_ROXANNE || tableId > REMATCH_JUAN)
        return TRAINER_NONE;
    ids = gRematchTable[tableId].trainerIds;
    if (!HasTrainerBeenFought(ids[0]))
        return TRAINER_NONE;

    if (!FlagGet(FLAG_SYS_GAME_CLEAR))
    {
        if (IsKantoFirstRematchUnlocked(tableId) && !HasTrainerBeenFought(ids[1]))
            return ids[1];
        return TRAINER_NONE;
    }

    if (!HasTrainerBeenFought(ids[2]))
        return ids[2];
    if (!HasTrainerBeenFought(ids[3]))
        return (VarGet(VAR_MAP_SCENE_ONE_ISLAND_POKEMON_CENTER_1F) >= 6) ? ids[3] : TRAINER_NONE;
    if (HasBeatenAllKantoRematchesOfTier(3))
        return ids[4];
    return TRAINER_NONE;
}

// Special: VAR_RESULT = TRUE once every leader's 2nd rematch is beaten (sets FLAG_BEAT_ALL_KANTO_2ND_REMATCHES).
bool8 CheckBeatAllKanto2ndRematches(void)
{
    if (!FlagGet(FLAG_BEAT_ALL_KANTO_2ND_REMATCHES) && HasBeatenAllKantoRematchesOfTier(2))
        FlagSet(FLAG_BEAT_ALL_KANTO_2ND_REMATCHES);
    return FlagGet(FLAG_BEAT_ALL_KANTO_2ND_REMATCHES);
}

// Special: VAR_RESULT = TRUE if the leader in VAR_0x8004 (first-battle trainer id) has beaten
// their 2nd rematch, i.e. their one-time prize is due.
bool8 HasBeatenKantoLeader2ndRematch(void)
{
    s32 tableId = FirstBattleTrainerIdToRematchTableId(gRematchTable, gSpecialVar_0x8004);
    if (tableId < REMATCH_ROXANNE || tableId > REMATCH_JUAN)
        return FALSE;
    return HasTrainerBeenFought(gRematchTable[tableId].trainerIds[2]);
}
#else
u16 GetKantoGymLeaderRematchTrainer(u32 tableId) { return TRAINER_NONE; }
bool8 CheckBeatAllKanto2ndRematches(void) { return FALSE; }
bool8 HasBeatenKantoLeader2ndRematch(void) { return FALSE; }
#endif // IS_FRLG
