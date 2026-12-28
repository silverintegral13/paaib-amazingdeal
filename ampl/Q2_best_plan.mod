#Q2 extra: Of all the plans with the minimum number of FFCs, find the one that
#gives same day delivery to the most demand potential
#Load after Q2_3a.mod or Q2_3b.mod, because it uses the same sets, parameters and x

#Minimum number of FFCs, filled in by Q2_best_plan.run after the first solve
param Best_N default Infinity;

var c{I} >= 0, <= 1; #1 if city i gets same day delivery, 0 if not

#Demand potential that gets same day delivery
maximize Same_Day_MP: sum{i in I}MP[i]*c[i];
subject to
#Number of FFCs stays at the minimum (used only once Best_N is known)
Keep_Minimum{1..1: Best_N < Infinity}: sum{j in I}x[j] <= Best_N;
#A city gets same day delivery only if at least one FFC is within the same day range
Covered{i in I}: c[i] <= sum{j in I}S[i,j]*x[j];
