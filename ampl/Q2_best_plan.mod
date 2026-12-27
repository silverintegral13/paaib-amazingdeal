# Q2 extra: among all plans with the minimum number of FFCs, take the one that
# gives same day delivery to the most demand potential.
# Load after Q2_3a.mod or Q2_3b.mod.
param Best_N default Infinity;           # minimum number of FFCs, filled in by the run file
var c{I} >= 0, <= 1;                     # 1 if city i has same day delivery

maximize Same_Day_MP: sum{i in I} MP[i] * c[i];

subject to Keep_Minimum{1..1: Best_N < Infinity}:
    sum{j in I} x[j] <= Best_N;

subject to Covered{i in I}:
    c[i] <= sum{j in I} S[i,j] * x[j];
