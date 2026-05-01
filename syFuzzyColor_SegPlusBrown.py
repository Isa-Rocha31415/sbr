"""================================================================

syFuzzyColor_SegPlusBrown.py
Required modules: syFuzzy.py, syFuzzyRules.py

Color image segmentation using fuzzy rules (plus BROWN)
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

Ver 2026-04-24, SanchezY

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
    # Add Violet (index 8)
    Violet = fuzzySET("VIO", TRAPEZOIDAL, 240, 270, 270, 300) # The label changed!
    Hue.addSet(Violet)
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
    Sat = fuzzyVAR("SATURATION", 0, 255, 5, "Sat") # The number of sets changed!
    Sat.fuzSet[0].label = "ZERO"
    Sat.fuzSet[1].label = "LOW"
    Sat.fuzSet[2].label = "MEDIUM"
    Sat.fuzSet[3].label = "HIGH"
    Sat.fuzSet[4].label = "MAXI"
    #
    Input.append(Sat)   # Input[1]
    
    # --------------------------------------------------
    # FUZZY VALUE (INPUT index 2)
    # --------------------------------------------------
    #
    Val = fuzzyVAR("VALUE", 0, 255, 4, "Val")  # The number of sets changed!
    Val.fuzSet[0].label = "LOW"
    Val.fuzSet[1].label = "MEDIUM"
    Val.fuzSet[2].label = "HIGH"
    Val.fuzSet[3].label = "MAXI"
    #
    Input.append(Val)   # Input[2]
    
    
    # OUTPUT VARIABLES
    # --------------------------------------------------    

    # Output 0: Hue label. WARNING: Only labels are needed!!!
    Hue_Output = fuzzyVAR("HUE_OUTPUT", 0, 360, 10, "Deg") # The number of sets changed!
    Hue_Output.fuzSet[0].label = "RED"
    Hue_Output.fuzSet[1].label = "YEL"
    Hue_Output.fuzSet[2].label = "GRE"
    Hue_Output.fuzSet[3].label = "CYA"
    Hue_Output.fuzSet[4].label = "BLU"
    Hue_Output.fuzSet[5].label = "MAG"
    Hue_Output.fuzSet[6].label = "R_D"    
    Hue_Output.fuzSet[7].label = "ORA"    
    Hue_Output.fuzSet[8].label = "VIO" # Changed    
    Hue_Output.fuzSet[9].label = "BRO" # Added    
    #
    Output.append(Hue_Output)
    
    # Output 1: Gray tone
    Gray = fuzzyVAR("GRAY_TONE", 0, 255, 4, "Gray") # The number of sets changed!
    Gray.fuzSet[0].label = "BLK"
    Gray.fuzSet[1].label = "D_G" # New
    Gray.fuzSet[2].label = "L_G" # New
    Gray.fuzSet[3].label = "WHT"
    #
    Output.append(Gray)

    # Show variable labels
    print("Defined inputs are ",end='')
    print([v.label for v in Input])
    print("Defined outputs are ",end='')
    print([v.label for v in Output])

  

    # --------------------------------------------------
    # FUZZY RULE Database
    # --------------------------------------------------
    print("\n\nRule Database...")    
    
    # # ORIGINAL RULE FOR RED (fo clarity sake)
    # # RED
    # rRed = fuzzyRULE()
    # rRed.addProposition("HUE", "RED", ANTECEDENT, AFIRMATION)
    # rRed.addProposition("SATURATION", "LOW", ANTECEDENT, NEGATION)
    # rRed.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    # rRed.addProposition("HUE_OUTPUT", "RED", CONSEQUENT, AFIRMATION)
    # Database.append(rRed)
    
    
    # Notice we merge both RED and R_D labels (like an "OR" of Rules)
    #
    #
    # BROWN-from-R_D (splitting Value)
    #
    rR_dBrownX = fuzzyRULE()  # MAXI VALUE R_D results in RED
    rR_dBrownX.addProposition("HUE","R_D",ANTECEDENT,AFIRMATION)
    rR_dBrownX.addProposition("SATURATION","ZERO",ANTECEDENT,NEGATION) 
    rR_dBrownX.addProposition("VALUE","MAXI",ANTECEDENT,AFIRMATION) 
    rR_dBrownX.addProposition("HUE_OUTPUT","RED",CONSEQUENT,AFIRMATION) 
    Database.append(rR_dBrownX) 
    #
    rR_dBrownH = fuzzyRULE()   # HIGH VALUE R_D results in RED
    rR_dBrownH.addProposition("HUE","R_D",ANTECEDENT,AFIRMATION) 
    rR_dBrownH.addProposition("SATURATION","ZERO",ANTECEDENT,NEGATION) 
    rR_dBrownH.addProposition("VALUE","HIGH",ANTECEDENT,AFIRMATION) 
    rR_dBrownH.addProposition("HUE_OUTPUT","RED",CONSEQUENT,AFIRMATION) 
    Database.append(rR_dBrownH) 
    #
    rR_dBrownM = fuzzyRULE()   # LOW VALUE R_D results in BROWN
    rR_dBrownM.addProposition("HUE","R_D",ANTECEDENT,AFIRMATION) 
    rR_dBrownM.addProposition("SATURATION","ZERO",ANTECEDENT,NEGATION) 
    rR_dBrownM.addProposition("VALUE","MEDIUM",ANTECEDENT,AFIRMATION) 
    rR_dBrownM.addProposition("HUE_OUTPUT","BRO",CONSEQUENT,AFIRMATION) 
    Database.append(rR_dBrownM) 
    #
    #
    # BROWN-from-RED (splitting Value)
    #
    rRedBrownX = fuzzyRULE()   # MAXI VALUE RED results in RED
    rRedBrownX.addProposition("HUE","RED",ANTECEDENT,AFIRMATION) 
    rRedBrownX.addProposition("SATURATION","ZERO",ANTECEDENT,NEGATION) 
    rRedBrownX.addProposition("VALUE","MAXI",ANTECEDENT,AFIRMATION) 
    rRedBrownX.addProposition("HUE_OUTPUT","RED",CONSEQUENT,AFIRMATION) 
    Database.append(rRedBrownX) 
    #
    rRedBrownH = fuzzyRULE()   # HIGH VALUE RED results in RED
    rRedBrownH.addProposition("HUE","RED",ANTECEDENT,AFIRMATION) 
    rRedBrownH.addProposition("SATURATION","ZERO",ANTECEDENT,NEGATION) 
    rRedBrownH.addProposition("VALUE","HIGH",ANTECEDENT,AFIRMATION) 
    rRedBrownH.addProposition("HUE_OUTPUT","RED",CONSEQUENT,AFIRMATION) 
    Database.append(rRedBrownH) 
    #
    rRedBrownM = fuzzyRULE()   # LOW VALUE RED results in BROWN
    rRedBrownM.addProposition("HUE","RED",ANTECEDENT,AFIRMATION) 
    rRedBrownM.addProposition("SATURATION","ZERO",ANTECEDENT,NEGATION) 
    rRedBrownM.addProposition("VALUE","MEDIUM",ANTECEDENT,AFIRMATION) 
    rRedBrownM.addProposition("HUE_OUTPUT","BRO",CONSEQUENT,AFIRMATION) 
    Database.append(rRedBrownM) 
    #



    # BROWN-from-ORA (splitting Value)
    #
    rOraBrownX = fuzzyRULE()  # MAXI VALUE ORA results in ORA
    rOraBrownX.addProposition("HUE","ORA",ANTECEDENT,AFIRMATION) 
    rOraBrownX.addProposition("SATURATION","ZERO",ANTECEDENT,NEGATION) 
    rOraBrownX.addProposition("VALUE","MAXI",ANTECEDENT,AFIRMATION) 
    rOraBrownX.addProposition("HUE_OUTPUT","ORA",CONSEQUENT,AFIRMATION) 
    Database.append(rOraBrownX) 
    #
    rOraBrownH = fuzzyRULE()  # HIGH VALUE ORA results in ORA
    rOraBrownH.addProposition("HUE","ORA",ANTECEDENT,AFIRMATION) 
    rOraBrownH.addProposition("SATURATION","ZERO",ANTECEDENT,NEGATION) 
    rOraBrownH.addProposition("VALUE","HIGH",ANTECEDENT,AFIRMATION) 
    rOraBrownH.addProposition("HUE_OUTPUT","ORA",CONSEQUENT,AFIRMATION) 
    Database.append(rOraBrownH) 
    #
    rOraBrownM = fuzzyRULE()  # MEDIUM VALUE ORA results in BROWN
    rOraBrownM.addProposition("HUE","ORA",ANTECEDENT,AFIRMATION) 
    rOraBrownM.addProposition("SATURATION","ZERO",ANTECEDENT,NEGATION) 
    rOraBrownM.addProposition("VALUE","MEDIUM",ANTECEDENT,AFIRMATION) 
    rOraBrownM.addProposition("HUE_OUTPUT","BRO",CONSEQUENT,AFIRMATION) 
    Database.append(rOraBrownM) 
    
    
    # YELLOW
    rYellow = fuzzyRULE()
    rYellow.addProposition("HUE", "YEL", ANTECEDENT, AFIRMATION)
    rYellow.addProposition("SATURATION", "ZERO", ANTECEDENT, NEGATION) # NOT_ZERO (now) instead NOT_LOW (before)
    rYellow.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rYellow.addProposition("HUE_OUTPUT", "YEL", CONSEQUENT, AFIRMATION)
    Database.append(rYellow)
    
    # GREEN
    rGreen = fuzzyRULE()
    rGreen.addProposition("HUE", "GRE", ANTECEDENT, AFIRMATION)
    rGreen.addProposition("SATURATION", "ZERO", ANTECEDENT, NEGATION) # NOT_ZERO (now) instead NOT_LOW (before)
    rGreen.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rGreen.addProposition("HUE_OUTPUT", "GRE", CONSEQUENT, AFIRMATION)
    Database.append(rGreen)
    
    # CYAN
    rCyan = fuzzyRULE()
    rCyan.addProposition("HUE", "CYA", ANTECEDENT, AFIRMATION)
    rCyan.addProposition("SATURATION", "ZERO", ANTECEDENT, NEGATION) # NOT_ZERO (now) instead NOT_LOW (before)
    rCyan.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rCyan.addProposition("HUE_OUTPUT", "CYA", CONSEQUENT, AFIRMATION)
    Database.append(rCyan)
    
    # BLUE
    rBlue = fuzzyRULE()
    rBlue.addProposition("HUE", "BLU", ANTECEDENT, AFIRMATION)
    rBlue.addProposition("SATURATION", "ZERO", ANTECEDENT, NEGATION)
    rBlue.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rBlue.addProposition("HUE_OUTPUT", "BLU", CONSEQUENT, AFIRMATION)
    Database.append(rBlue)
    
    # VIO
    rViolet = fuzzyRULE()
    rViolet.addProposition("HUE", "VIO", ANTECEDENT, AFIRMATION)
    rViolet.addProposition("SATURATION", "ZERO", ANTECEDENT, NEGATION)
    rViolet.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rViolet.addProposition("HUE_OUTPUT", "VIO", CONSEQUENT, AFIRMATION)
    Database.append(rViolet)
    
    # MAGENTA
    rMagenta = fuzzyRULE()
    rMagenta.addProposition("HUE", "MAG", ANTECEDENT, AFIRMATION)
    rMagenta.addProposition("SATURATION", "ZERO", ANTECEDENT, NEGATION)
    rMagenta.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
    rMagenta.addProposition("HUE_OUTPUT", "MAG", CONSEQUENT, AFIRMATION)
    Database.append(rMagenta)
    
    
    # WE HAVE TWO LEVELS OF GRAY. Split rules into rDGray, rLGray
    
    rWhite = fuzzyRULE() 
    rWhite.addProposition("SATURATION","ZERO",ANTECEDENT,AFIRMATION)  # Sat changed!!!
    rWhite.addProposition("VALUE","MAXI",ANTECEDENT,AFIRMATION)  # Val changed!!!
    rWhite.addProposition("GRAY_TONE","WHT",CONSEQUENT,AFIRMATION) 
    Database.append(rWhite) 
    
    lGray = fuzzyRULE()  # Gris claro
    lGray.addProposition("SATURATION","ZERO",ANTECEDENT,AFIRMATION)  # Sat changed!!!
    lGray.addProposition("VALUE","HIGH",ANTECEDENT,AFIRMATION)  # Val changed!!!
    lGray.addProposition("GRAY_TONE","L_G",CONSEQUENT,AFIRMATION) 
    Database.append(lGray) 
    
    dGray = fuzzyRULE()  # Gris oscuro
    dGray.addProposition("SATURATION","ZERO",ANTECEDENT,AFIRMATION)  # Sat changed!!!
    dGray.addProposition("VALUE","MEDIUM",ANTECEDENT,AFIRMATION)  # Val changed!!!
    dGray.addProposition("GRAY_TONE","D_G",CONSEQUENT,AFIRMATION) 
    Database.append(dGray) 
     
    rBlack = fuzzyRULE()
    rBlack.addProposition("VALUE","LOW",ANTECEDENT,AFIRMATION) # Val changed!!!
    rBlack.addProposition("GRAY_TONE","BLK",CONSEQUENT,AFIRMATION)
    Database.append(rBlack)

    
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
    # image_filename = "../cvImages/cc.jpg"
    # image_filename = "../cvImages/Colorwheel.png"
    image_filename = "../sbr/cvImages/color_chart.png"
    # image_filename = "../cvImages/color_chart_2.png"
    # image_filename = "../cvImages/colorTest1.jpg"
       
    img = cv2.imread(image_filename)
    if img is None:
        print("No input file or directory.")
        return    

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV_FULL)
    hue_rescale = 360.0/255.0 
    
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
        "VIO": (128, 0, 128),
        "MAG": (255, 0, 255),
        "BRO": (0, 75, 150),
        "BLK": (0, 0, 0),
        "D_G": (128, 128, 128),
        "L_G": (192, 192, 192),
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