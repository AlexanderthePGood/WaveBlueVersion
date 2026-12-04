#ifndef GUARD_TRAINER_REMATCH_H
#define GUARD_TRAINER_REMATCH_H

#include "constants/rematches.h"

void UpdateGymLeaderRematch(void);
s32 GetCurrentGymLeaderRematchLevel(void);
u16 GetKantoGymLeaderRematchTrainer(u32 tableId);
bool8 CheckBeatAllKanto2ndRematches(void);
bool8 HasBeatenKantoLeader2ndRematch(void);

#endif //GUARD_TRAINER_REMATCH_H
