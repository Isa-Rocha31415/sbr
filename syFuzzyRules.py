"""================================================================

syFuzzyRules.py

Complementary to syFuzzy.py
Fuzzy rule creation and basic evaluation

  Raul E. Sánchez-Yánez
  Universidad de Guanajuato, DICIS

# Warning!
This module is "in progress" but already useful for academic purposes.
It is a transcription of original code written in C, thus many
structure and programming facts lack of good object-oriented practices.

Notice we use the following global variables
Input = []
Output = []
Database = []
to be easily used in own applications.

Ver 2026-04-17, SanchezY

================================================================"""

# from syFuzzy import fuzzySET, fuzzyVAR, TRIANGULAR, TRAPEZOIDAL, GAUSSIANX, Input, Output

from syFuzzy import *

NEGATION   = 0
AFIRMATION = 1

ANTECEDENT = 0
CONSEQUENT = 1

# --------------------------------------------------
# VARIABLES GLOBALES (equivalente a vector<> C++)
# --------------------------------------------------

Input = []
Output = []
Database = []
    
    
class fuzzyPROP:
    def __init__(self, strVar, strSet, antec0_conseq1, afirmative1_negative0):
        self.idVar = -1
        self.idSet = -1
        self.afirmation1_negation0 = afirmative1_negative0
        self._set_values(strVar, strSet, antec0_conseq1)

    def setValues(self, strVar, strSet, antec0_conseq1, afirmative1_negative0):
        self.idVar = -1
        self.idSet = -1
        self.afirmation1_negation0 = afirmative1_negative0
        return self._set_values(strVar, strSet, antec0_conseq1)

    def _set_values(self, strVar, strSet, antec0_conseq1):
        if antec0_conseq1 == ANTECEDENT:
            var_list = Input
        else:
            var_list = Output

        # Buscar variable lingüística
        for v, var in enumerate(var_list):
            if var.label == strVar:
                self.idVar = v
                break

        if self.idVar == -1:
            labels = " ".join(v.label for v in var_list)
            print(f"\nLabel {strVar} not found. Valid labels are {labels}")
            return False

        # Buscar conjunto difuso
        for s, fs in enumerate(var_list[self.idVar].fuzSet):
            if fs.label == strSet:
                self.idSet = s
                break

        if self.idSet == -1:
            labels = " ".join(fs.label for fs in var_list[self.idVar].fuzSet)
            print(f"\nLabel {strSet} not found. Valid labels for sets are {labels}")
            return False

        return True


class fuzzyRULE:
    def __init__(self):
        self.antecedent = []
        self.consequent = []

    def show(self):
        print("If ", end="")

        for k in range(len(self.antecedent)):
            p = self.antecedent[k]
            var = Input[p.idVar]
            fs = var.fuzSet[p.idSet]

            print(f"{var.label} is ", end="")
            if p.afirmation1_negation0 == NEGATION:
                print("NOT-", end="")
            print(fs.label, end="")

            if k < len(self.antecedent) - 1:
                print(" and ", end="")

        print(" --> ", end="")

        for k in range(len(self.consequent)):
            p = self.consequent[k]
            var = Output[p.idVar]
            fs = var.fuzSet[p.idSet]

            print(f"{var.label} is ", end="")
            if p.afirmation1_negation0 == NEGATION:
                print("NOT-", end="")
            print(fs.label, end="")

            if k < len(self.consequent) - 1:
                print(" and ", end="")

        return True

    def addProposition(self, strVar, strSet, antec0_conseq1, afirmative1_negative0):
        prop = fuzzyPROP(strVar, strSet, antec0_conseq1, afirmative1_negative0)
        if antec0_conseq1 == ANTECEDENT:
            self.antecedent.append(prop)
        else:
            self.consequent.append(prop)
        return True

    def calculateActLevel(self, values):
        if len(values) != len(Input):
            print("\n\nError while evaluating rule.\n")
            return -1.0

        minMem = 2.0
        
        for p in self.antecedent:
            var = Input[p.idVar]
            fs = var.fuzSet[p.idSet]

            memb = fs.membership(values[p.idVar])

            if p.afirmation1_negation0 == NEGATION:
                memb = 1.0 - memb

            if memb < minMem:
                minMem = memb

        return minMem


def evaluate_values_in_rule_db(values):
    max_activ = -1
    best_rule = None

    for rule in Database:
        activ = rule.calculateActLevel(values)
        if activ > max_activ:
            max_activ = activ
            best_rule = rule

    return best_rule, max_activ



# ================================================================
# TEST
# ================================================================
def syFuzzyRules_TEST():
    
    # ==============================
    # Rules for Fuzzy Color Analysis
    # ==============================
    
    print("\n\nFuzzy Rules for Color Image Analysis Using Hue, Saturation and Value, by SanchezY.\n")
    print("We'll use a 3-input (hue,saturation,value) 2-output (hue or gray-tone) model.\n")
    
    # --------------------------------------------------
    # FUZZY HUE (INPUT index 0)
    # --------------------------------------------------
    
    Hue = fuzzyVAR("HUE", 0, 360, 7, "Deg")
    Hue.fuzSet[0].label = "RED"
    Hue.fuzSet[1].label = "YEL"
    Hue.fuzSet[2].label = "GRE"
    Hue.fuzSet[3].label = "CYA"
    Hue.fuzSet[4].label = "BLU"
    Hue.fuzSet[5].label = "MAG"
    Hue.fuzSet[6].label = "R_D"
    #
    # Add ORANGE (index 7)
    orange = fuzzySET("ORA", TRAPEZOIDAL, 0, 30, 30, 60)
    Hue.addSet(orange)
    # Modify red and yellow
    Hue.fuzSet[0].par[3] = Hue.fuzSet[7].par[1]
    Hue.fuzSet[1].par[0] = Hue.fuzSet[7].par[2]
    # Add PURPLE (index 8)
    purple = fuzzySET("PUR", TRAPEZOIDAL, 240, 270, 270, 300)
    Hue.addSet(purple)
    # Modify blue and magenta
    Hue.fuzSet[4].par[3] = Hue.fuzSet[8].par[1]
    Hue.fuzSet[5].par[0] = Hue.fuzSet[8].par[2]
    # Additional modifications
    green_core_left  = 75
    green_core_right = 150
    Hue.fuzSet[1].par[3] = green_core_left
    Hue.fuzSet[2].par[1] = green_core_left
    Hue.fuzSet[2].par[2] = green_core_right
    Hue.fuzSet[3].par[0] = green_core_right
    blue_core_left = 210
    Hue.fuzSet[3].par[3] = blue_core_left
    Hue.fuzSet[4].par[1] = blue_core_left
    #
    Input.append(Hue)   # Input[0]
    
    # --------------------------------------------------
    # FUZZY SATURATION (INPUT index 1)
    # --------------------------------------------------
    #
    Sat = fuzzyVAR("SATURATION", 0, 255, 3, "Sat")
    Sat.fuzSet[0].label = "LOW"
    Sat.fuzSet[1].label = "MEDIUM"
    Sat.fuzSet[2].label = "HIGH"
    #
    Input.append(Sat)   # Input[1]
    
    # --------------------------------------------------
    # FUZZY VALUE (INPUT index 2)
    # --------------------------------------------------
    #
    Val = fuzzyVAR("VALUE", 0, 255, 3, "Val")
    Val.fuzSet[0].label = "LOW"
    Val.fuzSet[1].label = "MEDIUM"
    Val.fuzSet[2].label = "HIGH"
    #
    Input.append(Val)   # Input[2]
    
    
    # OUTPUT VARIABLES
    # --------------------------------------------------    

    # Output 0: Hue label. WARNING: Only labels are needed!!!
    Hue_Output = fuzzyVAR("HUE_OUTPUT", 0, 360, 9, "Deg")
    Hue_Output.fuzSet[0].label = "RED"
    Hue_Output.fuzSet[1].label = "YEL"
    Hue_Output.fuzSet[2].label = "GRE"
    Hue_Output.fuzSet[3].label = "CYA"
    Hue_Output.fuzSet[4].label = "BLU"
    Hue_Output.fuzSet[5].label = "MAG"
    Hue_Output.fuzSet[6].label = "R_D"    
    Hue_Output.fuzSet[7].label = "ORA"    
    Hue_Output.fuzSet[8].label = "PUR"    
    #
    Output.append(Hue_Output)
    
    # Output 1: Gray tone
    Gray = fuzzyVAR("GRAY_TONE", 0, 255, 3, "Gray")
    Gray.fuzSet[0].label = "BLK"
    Gray.fuzSet[1].label = "GRY"
    Gray.fuzSet[2].label = "WHT"
    #
    Output.append(Gray)

    # Show variable labels
    print("Defined inputs are ",end='')
    print([v.label for v in Input])
    print("Defined outputs are ",end='')
    print([v.label for v in Output])

    # --------------------------------------------------
    # RULE DATABASE
    # --------------------------------------------------
    
    database = []
    
    print("\n\nDefining rules:")
    
    # BLACK
    rBlack = fuzzyRULE()
    rBlack.addProposition("VALUE", "LOW", ANTECEDENT, AFIRMATION)
    rBlack.addProposition("GRAY_TONE", "BLK", CONSEQUENT, AFIRMATION)
    database.append(rBlack)
    
    # RED
    rRed = fuzzyRULE()
    rRed.addProposition("HUE", "RED", ANTECEDENT, AFIRMATION)
    rRed.addProposition("SATURATION", "LOW", ANTECEDENT, NEGATION)
    rRed.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rRed.addProposition("HUE_OUTPUT", "RED", CONSEQUENT, AFIRMATION)
    database.append(rRed)
    
    # ORANGE
    rOrange = fuzzyRULE()
    rOrange.addProposition("HUE", "ORA", ANTECEDENT, AFIRMATION)
    rOrange.addProposition("SATURATION", "LOW", ANTECEDENT, NEGATION)
    rOrange.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rOrange.addProposition("HUE_OUTPUT", "ORA", CONSEQUENT, AFIRMATION)
    database.append(rOrange)
    
    # YELLOW
    rYellow = fuzzyRULE()
    rYellow.addProposition("HUE", "YEL", ANTECEDENT, AFIRMATION)
    rYellow.addProposition("SATURATION", "LOW", ANTECEDENT, NEGATION)
    rYellow.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rYellow.addProposition("HUE_OUTPUT", "YEL", CONSEQUENT, AFIRMATION)
    database.append(rYellow)
    
    # GREEN
    rGreen = fuzzyRULE()
    rGreen.addProposition("HUE", "GRE", ANTECEDENT, AFIRMATION)
    rGreen.addProposition("SATURATION", "LOW", ANTECEDENT, NEGATION)
    rGreen.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rGreen.addProposition("HUE_OUTPUT", "GRE", CONSEQUENT, AFIRMATION)
    database.append(rGreen)
    
    # CYAN
    rCyan = fuzzyRULE()
    rCyan.addProposition("HUE", "CYA", ANTECEDENT, AFIRMATION)
    rCyan.addProposition("SATURATION", "LOW", ANTECEDENT, NEGATION)
    rCyan.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rCyan.addProposition("HUE_OUTPUT", "CYA", CONSEQUENT, AFIRMATION)
    database.append(rCyan)
    
    # BLUE
    rBlue = fuzzyRULE()
    rBlue.addProposition("HUE", "BLU", ANTECEDENT, AFIRMATION)
    rBlue.addProposition("SATURATION", "LOW", ANTECEDENT, NEGATION)
    rBlue.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rBlue.addProposition("HUE_OUTPUT", "BLU", CONSEQUENT, AFIRMATION)
    database.append(rBlue)
    
    # PURPLE
    rPurple = fuzzyRULE()
    rPurple.addProposition("HUE", "PUR", ANTECEDENT, AFIRMATION)
    rPurple.addProposition("SATURATION", "LOW", ANTECEDENT, NEGATION)
    rPurple.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rPurple.addProposition("HUE_OUTPUT", "PUR", CONSEQUENT, AFIRMATION)
    database.append(rPurple)
    
    # MAGENTA
    rMagenta = fuzzyRULE()
    rMagenta.addProposition("HUE", "MAG", ANTECEDENT, AFIRMATION)
    rMagenta.addProposition("SATURATION", "LOW", ANTECEDENT, NEGATION)
    rMagenta.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rMagenta.addProposition("HUE_OUTPUT", "MAG", CONSEQUENT, AFIRMATION)
    database.append(rMagenta)
    
    # RED-DARK
    rR_d = fuzzyRULE()
    rR_d.addProposition("HUE", "R_D", ANTECEDENT, AFIRMATION)
    rR_d.addProposition("SATURATION", "LOW", ANTECEDENT, NEGATION)
    rR_d.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rR_d.addProposition("HUE_OUTPUT", "R_D", CONSEQUENT, AFIRMATION)
    database.append(rR_d)
    
    # GRAY
    rGray = fuzzyRULE()
    rGray.addProposition("SATURATION", "LOW", ANTECEDENT, AFIRMATION)
    rGray.addProposition("VALUE", "MEDIUM", ANTECEDENT, AFIRMATION)
    rGray.addProposition("GRAY_TONE", "GRY", CONSEQUENT, AFIRMATION)
    database.append(rGray)
    
    # WHITE
    rWhite = fuzzyRULE()
    rWhite.addProposition("SATURATION", "LOW", ANTECEDENT, AFIRMATION)
    rWhite.addProposition("VALUE", "HIGH", ANTECEDENT, AFIRMATION)
    rWhite.addProposition("GRAY_TONE", "WHT", CONSEQUENT, AFIRMATION)
    database.append(rWhite)
    
    # --------------------------------------------------
    # SHOW RULES
    # --------------------------------------------------
    
    for r, rule in enumerate(database):
        print(f"\nRule {r} ({len(rule.antecedent)} antecedents): ", end="")
        rule.show()
    
    
    # --------------------------------------------------
    # TEST VALUES
    # --------------------------------------------------
    
    values = [125, 150, 120]   # GREEN
    # values = [ 40, 150, 120]   # ORANGE
    # values = [180, 180, 150]   # CYA
    # values = [ 40,  30,  80]   # GRAY
    # values = [ 40,  13, 200]   # WHITE
    # values = [200,  90,  30]   # BLACK


    print("\n\nRULE EVALUATION:\n")
    
    maxActiv = -1
    maxActivId = -1
    
    for r, rule in enumerate(database):
        activ = rule.calculateActLevel(values)
        print(f"For ({values[0]},{values[1]},{values[2]}) activation level of rule {r} is {activ}.")
        if activ > maxActiv:
            maxActiv = activ
            maxActivId = r
    
    print(f'\nRule {maxActivId}: "', end="")
    database[maxActivId].show()
    print(f'" yields the highest activation level ({maxActiv})', end=" ")
    
    for c in database[maxActivId].consequent:
        outVar = Output[c.idVar]
        label = outVar.fuzSet[c.idSet].label
        print(f"hence, {outVar.label} is {label}")


# Run test if executed directly
if __name__ == "__main__":
    syFuzzyRules_TEST()