# Q2, case question 3(a), second method: the same question WITHOUT the set of top cities.
# The model finds the top cities itself through the constraint Bigger_First.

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

set TIERED := union{t in TIERS} MEMBERS[t];

var x{I} binary;                         # 1 if an FFC is located in city j
var y{TIERED} binary;                    # 1 if city i is counted as having same day delivery

minimize Num_FFC: sum{j in I} x[j];

subject to Next_Day{i in I}:
    sum{j in I} N[i,j] * x[j] >= 1;

subject to Same_Day_Link{i in TIERED}:
    y[i] <= sum{j in I} S[i,j] * x[j];

subject to Same_Day_Share{t in TIERS}:
    sum{i in MEMBERS[t]} y[i] >= NEED[t];

# a smaller city can be counted only if every bigger city of its tier is counted too
subject to Bigger_First{t in TIERS, i in MEMBERS[t], h in MEMBERS[t]: MP[i] > MP[h]}:
    y[h] <= y[i];
