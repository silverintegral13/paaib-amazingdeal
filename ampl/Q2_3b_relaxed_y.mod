#Q2 extra: Same as Q2_3b.mod, but y can be any value from 0 to 1
#Once x is 0 or 1, y can always be taken as 0 or 1, so the answer stays the same

#Number of cities
param NC;
#Cities (index i for the city served, j for a possible FFC location)
set I:= 1..NC;
#Tiers that need same day delivery (index t)
set TIERS;

#Name of the city
param NAME{I} symbolic;
#Tier of the city
param TIER{I} symbolic;
#Demand potential of the city
param MP{I};
#Distance Matrix (km)
param D{I, I};
#Next day delivery range (km)
param R_NDD;
#Same day delivery range (km)
param R_SDD;
#Share of the cities in tier t that need same day delivery
param SHARE{TIERS};

#Distance matrix turned into 1 or 0, as done in class
#1 if an FFC in city j gives next day delivery to city i, 0 if not
param N{i in I, j in I}:= if (D[i,j] <= R_NDD) then 1 else 0;
#1 if an FFC in city j gives same day delivery to city i, 0 if not
param S{i in I, j in I}:= if (D[i,j] <= R_SDD) then 1 else 0;

#Cities in tier t
set MEMBERS{t in TIERS}:= {i in I: TIER[i] = t};
#Number of cities needed in tier t, rounded up (1e-9 only guards against computer rounding)
param NEED{t in TIERS}:= ceil(SHARE[t]*card(MEMBERS[t]) - 1e-9);
#All cities that belong to one of these tiers
set TIERED:= union{t in TIERS}MEMBERS[t];

var x{I} binary; #1 if an FFC is opened in city j, 0 if not
var y{TIERED} >= 0, <= 1; #1 if city i is counted as getting same day delivery, 0 if not

#Number of FFCs opened
minimize Num_FFC: sum{j in I}x[j];
subject to
#Every city gets next day delivery from at least one FFC
Next_Day{i in I}: sum{j in I}N[i,j]*x[j] >= 1;
#A city can be counted only if at least one FFC gives it same day delivery
Same_Day_Link{i in TIERED}: y[i] <= sum{j in I}S[i,j]*x[j];
#Enough cities are counted in each tier
Same_Day_Share{t in TIERS}: sum{i in MEMBERS[t]}y[i] >= NEED[t];
