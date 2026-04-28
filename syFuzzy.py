"""================================================================

syFuzzy.py

Fuzzy Logic Tools
Combined module: fuzzySET + fuzzyVAR 

  Raul E. Sánchez-Yánez
  Universidad de Guanajuato, DICIS

Warning!
This module is "in progress" but already useful for academic purposes.

Python version by request (2026)
It is a transcription of original code written in C, thus many
structure and programming facts lack of good object-oriented practices.

Ver 2026-04-17, SanchezY

================================================================"""

import math


# ================================================================
# Constants
# ================================================================
TRIANGULAR = 1
TRAPEZOIDAL = 2
GAUSSIANX = 3

syPI = 3.1415926535897932385


# Variables globales usandas en la construcción de modelos
Input = []
Output = []

# ================================================================
# Utility Functions
# ================================================================
def ToRange(value, low, high):
    return max(min(value, high), low)


def syGaussian_ZgivenX(x):
    x2 = x * x
    return 1.0 / (2.490895 + 1.466003 * x2 - 0.024393 * x2 * x2 + 0.178257 * x2 * x2 * x2)


def syGaussian_PgivenX(x):
    return 1.0 - 0.5 * (1.0 + 0.0498673470 * x + 0.0211410061 * x * x +
                        0.0032776263 * x * x * x + 0.0000380036 * x ** 4 +
                        0.0000488906 * x ** 5 + 0.0000053830 * x ** 6) ** (-16)


def syGaussian_XgivenP(P):
    t = math.sqrt(math.log(1/(P*P)))
    return t - (2.30753 + 0.27061*t) / (1 + 0.99229*t + 0.04481*t*t)


# ================================================================
# Class fuzzySET
# ================================================================
class fuzzySET:
    def __init__(self, lbl="GEN_SET", shp=TRAPEZOIDAL, p0=0.0, p1=0.5, p2=0.5, p3=1.0):
        self.label = lbl
        self.shape = shp
        self.par = [p0, p1, p2, p3]

    # ------------------------------------------------------------------
    def showValues(self):
        p = self.par
        if self.shape == TRIANGULAR:
            print(f'"{self.label}"; shape TRIANG; {{{p[0]}, {p[1]}, {p[3]}}}.')
        elif self.shape == TRAPEZOIDAL:
            print(f'"{self.label}"; shape TRAPEZ; {{{p[0]}, {p[1]}, {p[2]}, {p[3]}}}.')
        else:
            print(f'"{self.label}"; shape GAUSS; {{{p[0]}, {p[1]}, {p[3]}}}.')
        return True


    # ------------------------------------------------------------------
    def setValues(self,lbl="GEN_SET", shp=TRAPEZOIDAL, p0=0.0, p1=0.5, p2=0.5, p3=1.0):
        self.label = lbl
        self.shape = shp
        self.par[0] = p0;
        self.par[1] = p1;
        self.par[2] = p2;
        self.par[3] = p3;        
        return True


    # ------------------------------------------------------------------
    def membership(self, value):
        p = self.par

        if self.shape in (TRIANGULAR, TRAPEZOIDAL):
            if value < p[0] or value > p[3]:
                return 0.0
            if value < p[1]:
                return (value - p[0]) / (p[1] - p[0])
            elif value > p[2]:
                return (p[3] - value) / (p[3] - p[2])
            return 1.0

        elif self.shape == GAUSSIANX:
            if value > p[2]:
                x = (value - p[2]) / (p[3] - p[2])
            else:
                x = (value - p[1]) / (p[1] - p[0])

            result = math.sqrt(2.0 * syPI) * syGaussian_ZgivenX(x)
            return min(result, 1.0)

        return 0.0

    # ------------------------------------------------------------------
    def area(self, m):
        p = self.par

        if self.shape in (TRIANGULAR, TRAPEZOIDAL):
            return m * (p[2] - p[1] + 0.5*(2-m)*(p[1]-p[0])) + 0.5*m*(2-m)*(p[3]-p[2])

        elif self.shape == GAUSSIANX:
            V = math.sqrt(2.0 * syPI)
            HL = p[1] - p[0]
            HR = p[3] - p[2]
            Z = m / V
            x = math.sqrt(-2.0 * math.log(m))

            A4 = 1.0 - syGaussian_PgivenX(x)
            A3 = x * Z
            A1 = A4
            A2 = A3

            A1 *= V * HL
            A2 *= V * HL
            A3 *= V * HR
            A4 *= V * HR

            return A1 + A2 + A3 + A4

        return 0.0

    # ------------------------------------------------------------------
    def momentum(self, m):
        if m == 0:
            return 0.0

        p = self.par

        if self.shape in (TRIANGULAR, TRAPEZOIDAL):
            return (
                m*(p[2]-p[0]*(1-m)-m*p[1]) *
                (p[2]-0.5*(p[2]-p[0]*(1-m)-m*p[1]))
                +
                (0.5*m*m*(p[1]-p[0])) *
                (p[0]*(1-(2.06/3.0)*m)+(2.0/3.0)*m*p[1])
                +
                m*(1-m)*(p[3]-p[2]) *
                (0.5*(1-m)*(p[3]-p[2]) + p[2])
                +
                0.5*m*m*(p[3]-p[2]) *
                (p[3] - (2.0/3.0)*m*(p[3]-p[2]))
            )

        elif self.shape == GAUSSIANX:
            V = math.sqrt(2.0 * syPI)
            HL = p[1] - p[0]
            HR = p[3] - p[2]
            Z = m / V
            x = math.sqrt(-2.0 * math.log(m))

            A4 = 1.0 - syGaussian_PgivenX(x)
            A3 = x * Z
            A1 = A4
            A2 = A3

            A1 *= V * HL
            A2 *= V * HL
            A3 *= V * HR
            A4 *= V * HR

            c1 = p[1] - (1/3)*(p[1]-p[0])*(2*x+3)
            c2 = p[1] - 0.5*x*(p[1]-p[0])
            c3 = p[2] + 0.5*x*(p[3]-p[2])
            c4 = p[2] + (1/3)*(p[3]-p[2])*(2*x+3)

            return A1*c1 + A2*c2 + A3*c3 + A4*c4

        return -111111.111111


# ================================================================
# Class fuzzyVAR
# with multi-constructor detection in __init__
# ================================================================
class fuzzyVAR:
    def __init__(self, *args):
        self.fuzSet = []

        # ------------------------------------------------------------
        # Constructor 1: fuzzyVAR()
        # ------------------------------------------------------------
        if len(args) == 0:
            self.label = "GENERIC_VAR"
            self.lowLimit = 0.0
            self.upLimit = 1.0
            self.numSets = 0
            self.units = "units"
            return

        # ------------------------------------------------------------
        # Constructor 2: fuzzyVAR(int numberOfSets)
        # ------------------------------------------------------------
        if len(args) == 1 and isinstance(args[0], int):
            numberOfSets = args[0]

            if numberOfSets < 2:
                print("\nNumber of fuzzy sets must be at least 2.\n")
                self.label = "GENERIC_VAR"
                self.lowLimit = 0.0
                self.upLimit = 1.0
                self.numSets = 0
                self.units = "units"
                return

            self.label = "GENERIC_VAR"
            self.lowLimit = 0.0
            self.upLimit = 100.0
            self.numSets = numberOfSets
            self.units = "units"

            delta = (self.upLimit - self.lowLimit) / (self.numSets - 1)

            left = fuzzySET("LBL_0", TRAPEZOIDAL,
                            self.lowLimit, self.lowLimit,
                            self.lowLimit, self.lowLimit + delta)
            self.fuzSet.append(left)

            for k in range(1, numberOfSets - 1):
                name = f"LBL_{k}"
                fz = fuzzySET(name, TRAPEZOIDAL,
                              (k - 1)*delta, k*delta, k*delta, (k + 1)*delta)
                self.fuzSet.append(fz)

            right = fuzzySET(f"LBL_{numberOfSets - 1}", TRAPEZOIDAL,
                             self.upLimit - delta, self.upLimit,
                             self.upLimit, self.upLimit)
            self.fuzSet.append(right)

            return

        # ------------------------------------------------------------
        # Constructor 3: fuzzyVAR(lbl, lowLim, upLim, nSets, units)
        # ------------------------------------------------------------
        if len(args) == 5:
            lbl, lowLim, upLim, nSets, units = args

            self.label = lbl
            self.lowLimit = lowLim
            self.upLimit = upLim
            self.numSets = nSets
            self.units = units

            delta = (self.upLimit - self.lowLimit) / (self.numSets - 1)

            left = fuzzySET("L_0", TRAPEZOIDAL,
                            self.lowLimit, self.lowLimit,
                            self.lowLimit, self.lowLimit + delta)
            self.fuzSet.append(left)

            for k in range(1, nSets - 1):
                name = f"L_{k}"
                fz = fuzzySET(name, TRAPEZOIDAL,
                              self.lowLimit + (k - 1)*delta,
                              self.lowLimit + k*delta,
                              self.lowLimit + k*delta,
                              self.lowLimit + (k + 1)*delta)
                self.fuzSet.append(fz)

            right = fuzzySET(f"L_{nSets - 1}", TRAPEZOIDAL,
                             self.upLimit - delta, self.upLimit,
                             self.upLimit, self.upLimit)
            self.fuzSet.append(right)

            return

        raise TypeError("Invalid constructor parameters for fuzzyVAR")

    # ------------------------------------------------------------------
    def addSet(self, fuzzy_set):
        self.fuzSet.append(fuzzy_set)
        self.numSets += 1
        return True

    # ------------------------------------------------------------------
    def showValues(self):
        print(f'Linguistic variable "{self.label}" in the range of '
              f'[{self.lowLimit}, {self.upLimit}] {self.units}, '
              f'including {self.numSets} fuzzy sets:')
        for s in self.fuzSet:
            s.showValues()
        print()
        return True

    # ------------------------------------------------------------------
    def setLabel(self, lbl):
        self.label = lbl
        return True

    def setRange(self, lowLim, upLim):
        self.lowLimit = lowLim
        self.upLimit = upLim
        return True


# ================================================================
# TEST FUNCTIONS
# ================================================================
def syFz1_Sets_TEST():
    print("\n--- TEST fuzzySET ---\n")

    testSet = fuzzySET()
    testSet.showValues()

    testSet.label = "FIRST"
    testSet.shape = TRIANGULAR
    testSet.par = [-5, 0, 0, 5]

    testSet.showValues()

    x = 2
    m = testSet.membership(x)
    area = testSet.area(m)
    mom = testSet.momentum(m)
    print(f"\nMembership FIRST({x}) = {m},  area={area},  momentum={mom}")


def syFz2_Var_TEST():
    print("\n--- TEST fuzzyVAR ---\n")

    dummy = fuzzyVAR()
    dummy.showValues()

    dummy.setLabel("NEW_VAR")
    dummy.setRange(-10, 10)
    dummy.showValues()

    A = fuzzySET("A", TRIANGULAR, -5, 0, 0, 5)
    dummy.addSet(A)
    dummy.showValues()

    dummy2 = fuzzyVAR(5)
    dummy2.showValues()

    testVar = fuzzyVAR("AGE", 0, 100, 3, "years")
    testVar.showValues()

    tst = 76
    tst = ToRange(tst, testVar.lowLimit, testVar.upLimit)

    print(f"\nMemberships for {tst}:")
    for fs in testVar.fuzSet:
        print(f"{fs.label}: {fs.membership(tst)}")


# ================================================================
# END OF MODULE
# ================================================================

# Run test if executed directly
if __name__ == "__main__":
    # syFz1_Sets_TEST()
    syFz2_Var_TEST()