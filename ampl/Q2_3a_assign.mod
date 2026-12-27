# Q2 extra, 3(a) as an assignment model: every city is given to one FFC

param NC integer > 0;                    # number of cities
set I := 1..NC;                          # cities, also the possible FFC locations
set TIERS;                               # tiers that need same day coverage

param NAME{I} symbolic;                  # city name
param TIER{I} symbolic;                  # tier of the city
param MP{I} >= 0;                        # demand potential
param D{I,I} >= 0;                       # distance in km
param R_NDD > 0;                         # next day range in km
param R_SDD > 0;                         # same day range in km
param SHARE{TIERS} >= 0, <= 1;           # share of the tier's cities needing same day

# distance matrix turned into 1 or 0, as done in class
param N{i in I, j in I} := if D[i,j] <= R_NDD then 1 else 0;   # 1 if an FFC in j gives city i next day delivery
param S{i in I, j in I} := if D[i,j] <= R_SDD then 1 else 0;   # 1 if an FFC in j gives city i same day delivery
set MEMBERS{t in TIERS} := {i in I: TIER[i] = t};

# number of cities needed in each tier, rounded up (1e-9 guards against 31.4999999)
param NEED{t in TIERS} := ceil(SHARE[t] * card(MEMBERS[t]) - 1e-9);

# rank of a city inside its tier by demand potential (1 = highest)
param RANK{t in TIERS, i in MEMBERS[t]} :=
    1 + card({h in MEMBERS[t]: MP[h] > MP[i] or (MP[h] = MP[i] and h < i)});

# cities that must get same day delivery
set MUST := union{t in TIERS} {i in MEMBERS[t]: RANK[t,i] <= NEED[t]};

# FFC cities that may serve city i: same day range if i needs it, else next day range
set SERVE{i in I} := {j in I: (if i in MUST then S[i,j] else N[i,j]) = 1};

var x{I} binary;                         # 1 if an FFC is located in city j
var y{i in I, j in SERVE[i]} >= 0;       # 1 if city i is served from the FFC in city j

minimize Num_FFC: sum{j in I} x[j];

subject to Serve_Once{i in I}:
    sum{j in SERVE[i]} y[i,j] = 1;

subject to Open_First{i in I, j in SERVE[i]}:
    y[i,j] <= x[j];
