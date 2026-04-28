"""================================================================

syFuzzyColor_Seg.py
Required modules: syFuzzy.py, syFuzzyRules.py

Color image segmentation using fuzzy rules
Antecedents: Hue, Saturation and Value
Consequents: Labels for Output_hue, Gray_tone


  Raul E. Sánchez-Yánez
  Universidad de Guanajuato, DICIS

# Warning!
This module is "in progress" but already useful for academic purposes.
It is a transcription of original code written in C, thus many
structure and programming facts lack of good object-oriented practices.

Notice we use the following global variables (not to be used in future apps)
Input = []
Output = []
Database = []
in order to use the "syFuzzyRules.py" module seamlessly.

Ver 2026-04-20, SanchezY

================================================================"""



import cv2
import numpy as np

from syFuzzy import *
from syFuzzyRules import *


def main():
    
    # ==============================
    # Fuzzy Color Segmentation
    # ==============================
    
    print("\n\nFuzzy Rules for Color Image Segmentation Using Hue, Saturation and Value, by SanchezY.\n")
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
    # FUZZY RULE DATABASE
    # --------------------------------------------------
    print("\n\nRule database...")
    
    # BLACK
    rBlack = fuzzyRULE()
    rBlack.addProposition("VALUE", "LOW", ANTECEDENT, AFIRMATION)
    rBlack.addProposition("GRAY_TONE", "BLK", CONSEQUENT, AFIRMATION)
    Database.append(rBlack)
    
    # RED
    rRed = fuzzyRULE()
    rRed.addProposition("HUE", "RED", ANTECEDENT, AFIRMATION)
    rRed.addProposition("SATURATION", "LOW", ANTECEDENT, NEGATION)
    rRed.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rRed.addProposition("HUE_OUTPUT", "RED", CONSEQUENT, AFIRMATION)
    Database.append(rRed)
    
    # ORANGE
    rOrange = fuzzyRULE()
    rOrange.addProposition("HUE", "ORA", ANTECEDENT, AFIRMATION)
    rOrange.addProposition("SATURATION", "LOW", ANTECEDENT, NEGATION)
    rOrange.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rOrange.addProposition("HUE_OUTPUT", "ORA", CONSEQUENT, AFIRMATION)
    Database.append(rOrange)
    
    # YELLOW
    rYellow = fuzzyRULE()
    rYellow.addProposition("HUE", "YEL", ANTECEDENT, AFIRMATION)
    rYellow.addProposition("SATURATION", "LOW", ANTECEDENT, NEGATION)
    rYellow.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rYellow.addProposition("HUE_OUTPUT", "YEL", CONSEQUENT, AFIRMATION)
    Database.append(rYellow)
    
    # GREEN
    rGreen = fuzzyRULE()
    rGreen.addProposition("HUE", "GRE", ANTECEDENT, AFIRMATION)
    rGreen.addProposition("SATURATION", "LOW", ANTECEDENT, NEGATION)
    rGreen.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rGreen.addProposition("HUE_OUTPUT", "GRE", CONSEQUENT, AFIRMATION)
    Database.append(rGreen)
    
    # CYAN
    rCyan = fuzzyRULE()
    rCyan.addProposition("HUE", "CYA", ANTECEDENT, AFIRMATION)
    rCyan.addProposition("SATURATION", "LOW", ANTECEDENT, NEGATION)
    rCyan.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rCyan.addProposition("HUE_OUTPUT", "CYA", CONSEQUENT, AFIRMATION)
    Database.append(rCyan)
    
    # BLUE
    rBlue = fuzzyRULE()
    rBlue.addProposition("HUE", "BLU", ANTECEDENT, AFIRMATION)
    rBlue.addProposition("SATURATION", "LOW", ANTECEDENT, NEGATION)
    rBlue.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rBlue.addProposition("HUE_OUTPUT", "BLU", CONSEQUENT, AFIRMATION)
    Database.append(rBlue)
    
    # PURPLE
    rPurple = fuzzyRULE()
    rPurple.addProposition("HUE", "PUR", ANTECEDENT, AFIRMATION)
    rPurple.addProposition("SATURATION", "LOW", ANTECEDENT, NEGATION)
    rPurple.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rPurple.addProposition("HUE_OUTPUT", "PUR", CONSEQUENT, AFIRMATION)
    Database.append(rPurple)
    
    # MAGENTA
    rMagenta = fuzzyRULE()
    rMagenta.addProposition("HUE", "MAG", ANTECEDENT, AFIRMATION)
    rMagenta.addProposition("SATURATION", "LOW", ANTECEDENT, NEGATION)
    rMagenta.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rMagenta.addProposition("HUE_OUTPUT", "MAG", CONSEQUENT, AFIRMATION)
    Database.append(rMagenta)
    
    # RED-DARK
    rR_d = fuzzyRULE()
    rR_d.addProposition("HUE", "R_D", ANTECEDENT, AFIRMATION)
    rR_d.addProposition("SATURATION", "LOW", ANTECEDENT, NEGATION)
    rR_d.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rR_d.addProposition("HUE_OUTPUT", "R_D", CONSEQUENT, AFIRMATION)
    Database.append(rR_d)
    
    # GRAY
    rGray = fuzzyRULE()
    rGray.addProposition("SATURATION", "LOW", ANTECEDENT, AFIRMATION)
    rGray.addProposition("VALUE", "MEDIUM", ANTECEDENT, AFIRMATION)
    rGray.addProposition("GRAY_TONE", "GRY", CONSEQUENT, AFIRMATION)
    Database.append(rGray)
    
    # WHITE
    rWhite = fuzzyRULE()
    rWhite.addProposition("SATURATION", "LOW", ANTECEDENT, AFIRMATION)
    rWhite.addProposition("VALUE", "HIGH", ANTECEDENT, AFIRMATION)
    rWhite.addProposition("GRAY_TONE", "WHT", CONSEQUENT, AFIRMATION)
    Database.append(rWhite)
    
    # --------------------------------------------------
    # SHOW RULES
    # --------------------------------------------------
    for r, rule in enumerate(Database):
        print(f"\nRule {r} ({len(rule.antecedent)} antecedents): ", end="")
        rule.show()
    
    
    
    
    # --------------------------------------------------
    # INPUT IMAGE READING AND PREPROCESSING
    # --------------------------------------------------
    
    # image_filename = "../cvImages/pump.jpg"
    image_filename = "../cvImages/cc.jpg"
    # image_filename = "../cvImages/Colorwheel.png"
    # image_filename = "../cvImages/color_chart.png"
    # image_filename = "../cvImages/color_chart_2.png"
    # image_filename = "../cvImages/colorTest1.jpg"
       
    img = cv2.imread(image_filename)
    if img is None:
        print("No input file or directory.")
        return    

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV_FULL)
    hue_rescale = 360/255;
    
    height, width = hsv.shape[:2]
    output_img = np.zeros_like(img)
    
    # Color palette for defined labels
    color_map = {
        "RED": (0, 0, 255),
        "ORA": (0, 165, 255),
        "YEL": (0, 255, 255),
        "GRE": (0, 255, 0),
        "CYA": (255, 255, 0),
        "BLU": (255, 0, 0),
        "PUR": (128, 0, 128),
        "MAG": (255, 0, 255),
        "R_D": (0, 0, 255),
        "GRY": (128, 128, 128),
        "BLK": (0, 0, 0),
        "WHT": (255, 255, 255),
    }
    
    print(f"\n\nPixel-wise segmentation of input image (using the fuzzy model {height*width} times)...")
    
    for y in range(height):
        for x in range(width):
            h, s, v = hsv[y, x]
    
            # OpenCV H ∈ [0,179] → fuzzy H ∈ [0,360]
            values = [h * hue_rescale, float(s), float(v)]
    
            rule, activ = evaluate_values_in_rule_db(values)
    
            if rule is None or activ <= 0:
                continue
    
            for c in rule.consequent:
                out_var = Output[c.idVar]
                out_label = out_var.fuzSet[c.idSet].label
    
                if out_label in color_map:
                    output_img[y, x] = color_map[out_label]
    
    # # --------------------------------------------------
    # # SEGMENTATION RESULT
    # # --------------------------------------------------
    cv2.namedWindow("Input",cv2.WINDOW_NORMAL)
    cv2.imshow("Input", img)
    cv2.namedWindow("Segmented",cv2.WINDOW_NORMAL)
    cv2.imshow("Segmented", output_img)
        
    cv2.waitKey(0)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()