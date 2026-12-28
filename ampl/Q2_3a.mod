#Q2, case question 3(a), first method: the TOP cities of each tier must get same day delivery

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
#Rank of city i in its tier by demand potential: 1 + number of cities ahead of it
#If two cities have the same demand potential, the one with the smaller number is ahead
param RANK{t in TIERS, i in MEMBERS[t]}:= 1 + card({h in MEMBERS[t]: MP[h] > MP[i] or (MP[h] = MP[i] and h < i)});
#Top cities of each tier, which must get same day delivery (the set U in the document)
set MUST:= union{t in TIERS}{i in MEMBERS[t]: RANK[t,i] <= NEED[t]};

var x{I} binary; #1 if an FFC is opened in city j, 0 if not

#Number of FFCs opened
minimize Num_FFC: sum{j in I}x[j];
subject to
#Every city gets next day delivery from at least one FFC
Next_Day{i in I}: sum{j in I}N[i,j]*x[j] >= 1;
#Every top city gets same day delivery from at least one FFC
Same_Day{i in MUST}: sum{j in I}S[i,j]*x[j] >= 1;
