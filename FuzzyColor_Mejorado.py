"""================================================================
Mejora de la Estimacion de los colores Cian, Azul, Morado y Grises
================================================================"""

import cv2
import numpy as np

from syFuzzy import *
from syFuzzyRules import *
from syFuzzyPlot import * 

def main():
    print("\n\nIniciando la Segmentación Difusa...")
    
    # --------------------------------------------------
    # 1.MATIZ (HUE) 
    # --------------------------------------------------

    # Crear 7 triangulos para cada color posible
    var_Hue = fuzzyVAR("HUE", 0, 360, 7, "Deg")
    var_Hue.fuzSet[0].label = "RED"
    var_Hue.fuzSet[1].label = "YEL"
    var_Hue.fuzSet[2].label = "GRE"
    var_Hue.fuzSet[3].label = "CYA"
    var_Hue.fuzSet[4].label = "BLU"
    var_Hue.fuzSet[5].label = "MAG"
    var_Hue.fuzSet[6].label = "R_D"
    
    # Añadir el naranja
    orange = fuzzySET("ORA", TRAPEZOIDAL, 0, 30, 30, 60)
    var_Hue.addSet(orange)


    # Modificar el amarillo y rojo como en clase:
    var_Hue.fuzSet[0].par[3] = var_Hue.fuzSet[7].par[1]
    var_Hue.fuzSet[1].par[0] = var_Hue.fuzSet[7].par[2]
    
    # Morado / Violeta  Añadir el violeta Aquí  arreglar esto. 
    Violet = fuzzySET("VIO", TRAPEZOIDAL, 240, 270, 270, 300) 
    var_Hue.addSet(Violet)
    

    # Ajuste Magenta como el de clase
    var_Hue.fuzSet[4].par[3] = var_Hue.fuzSet[8].par[1]
    var_Hue.fuzSet[5].par[0] = var_Hue.fuzSet[8].par[2]

    # Modificación del Verde como en clase: 
    green_core_left  = 75
    green_core_right = 150
    var_Hue.fuzSet[1].par[3] = green_core_left
    var_Hue.fuzSet[2].par[1] = green_core_left
    var_Hue.fuzSet[2].par[2] = green_core_right
    var_Hue.fuzSet[3].par[0] = green_core_right
    blue_core_left = 210
    var_Hue.fuzSet[3].par[3] = blue_core_left
    var_Hue.fuzSet[4].par[1] = blue_core_left

    # Ajustes para mejorar la estimacion del color Cian(3), Azul(4) Y Magenta(5)
    var_Hue.fuzSet[3].par = [150, 165, 195, 210]  # Cyan
    var_Hue.fuzSet[4].par = [195, 215, 240, 255]  # Azul 
    var_Hue.fuzSet[5].par = [280, 305, 330, 360]  # Magenta 
    
    Input.append(var_Hue)
    fig, _ = plot_fuzzy_var(var_Hue)
    fig.show()
    # --------------------------------------------------
    # 2. SATURACIÓN
    # --------------------------------------------------
    # Añadir 5 niveles de saturación 
    var_Sat = fuzzyVAR("SATURATION", 0, 255, 5, "Sat")
    var_Sat.fuzSet[0].label = "ZERO"
    var_Sat.fuzSet[1].label = "LOW"
    var_Sat.fuzSet[2].label = "MEDIUM"
    var_Sat.fuzSet[3].label = "HIGH"
    var_Sat.fuzSet[4].label = "MAXI"
    
    # Aqui empieza la mejora para los grises 
    var_Sat.fuzSet[0].par = [0.0, 0.0, 50.0, 90.0] # Modificar el ZERO label
    
    

    Input.append(var_Sat)
    fig, _ = plot_fuzzy_var(var_Sat)
    fig.show()
    # --------------------------------------------------
    # 3.VALOR
    # --------------------------------------------------
    # Crea 4 valores para valor 
    var_Val = fuzzyVAR("VALUE", 0, 255, 4, "Val")
    var_Val.fuzSet[0].label = "LOW"
    var_Val.fuzSet[1].label = "MEDIUM"
    var_Val.fuzSet[2].label = "HIGH"
    var_Val.fuzSet[3].label = "MAXI"
    
    Input.append(var_Val)
    
    # --------------------------------------------------
    # VARIABLES DE SALIDA
    # --------------------------------------------------    
    Hue_Output = fuzzyVAR("HUE_OUTPUT", 0, 360, 10, "Deg")
    labels_hue = ["RED", "YEL", "GRE", "CYA", "BLU", "MAG", "R_D", "ORA", "VIO", "BRO"]
    for i, label in enumerate(labels_hue):
        Hue_Output.fuzSet[i].label = label
    Output.append(Hue_Output)
    
    Gray_Output = fuzzyVAR("GRAY_TONE", 0, 255, 4, "Gray")
    labels_gray = ["BLK", "D_G", "L_G", "WHT"]
    for i, label in enumerate(labels_gray):
        Gray_Output.fuzSet[i].label = label
    Output.append(Gray_Output)

    # --------------------------------------------------
    # REGLAS
    # --------------------------------------------------
    print("\nGenerando Base de Reglas...")    
    
    # Café (BROWN)
    niveles_val = ["MAXI", "HIGH", "MEDIUM"]
    salidas_red = ["RED", "RED", "BRO"]
    
    # Café desde Rojo Oscuro (R_D)
    for val, out in zip(niveles_val, salidas_red):
        regla = fuzzyRULE()
        regla.addProposition("HUE", "R_D", ANTECEDENT, AFIRMATION)
        regla.addProposition("SATURATION", "ZERO", ANTECEDENT, NEGATION)
        regla.addProposition("VALUE", val, ANTECEDENT, AFIRMATION)
        regla.addProposition("HUE_OUTPUT", out, CONSEQUENT, AFIRMATION)
        Database.append(regla)

    # Café desde Rojo puro (RED)
    for val, out in zip(niveles_val, salidas_red):
        regla = fuzzyRULE()
        regla.addProposition("HUE", "RED", ANTECEDENT, AFIRMATION)
        regla.addProposition("SATURATION", "ZERO", ANTECEDENT, NEGATION)
        regla.addProposition("VALUE", val, ANTECEDENT, AFIRMATION)
        regla.addProposition("HUE_OUTPUT", out, CONSEQUENT, AFIRMATION)
        Database.append(regla)
        
    # Café desde Naranja (ORA)
    salidas_ora = ["ORA", "ORA", "BRO"]
    for val, out in zip(niveles_val, salidas_ora):
        regla = fuzzyRULE()
        regla.addProposition("HUE", "ORA", ANTECEDENT, AFIRMATION)
        regla.addProposition("SATURATION", "ZERO", ANTECEDENT, NEGATION)
        regla.addProposition("VALUE", val, ANTECEDENT, AFIRMATION)
        regla.addProposition("HUE_OUTPUT", out, CONSEQUENT, AFIRMATION)
        Database.append(regla)

    # Matiz
    colores_simples = ["YEL", "GRE", "CYA", "BLU", "VIO", "MAG"]
    for color in colores_simples:
        regla_color = fuzzyRULE()
        regla_color.addProposition("HUE", color, ANTECEDENT, AFIRMATION)
        regla_color.addProposition("SATURATION", "ZERO", ANTECEDENT, NEGATION)
        regla_color.addProposition("VALUE", "LOW", ANTECEDENT, NEGATION)
        regla_color.addProposition("HUE_OUTPUT", color, CONSEQUENT, AFIRMATION)
        Database.append(regla_color)
    
    # Grises (Blanco, Grises y Negro)
    # Con la ampliacion del 0 sera más preciso que detecten esos colores.
    """
    SI S es ZERO Y V es LOW -> GRAY_TONE es BLK (Negro).
    SI S es ZERO Y V es MEDIUM -> GRAY_TONE es D_G (Gris Oscuro).
    SI S es ZERO Y V es HIGH -> GRAY_TONE es L_G (Gris Claro).
    SI S es ZERO Y V es MAXI -> GRAY_TONE es WHT (Blanco).
    """
    regla_Blanco = fuzzyRULE() 
    regla_Blanco.addProposition("SATURATION","ZERO",ANTECEDENT,AFIRMATION) 
    regla_Blanco.addProposition("VALUE","MAXI",ANTECEDENT,AFIRMATION) 
    regla_Blanco.addProposition("GRAY_TONE","WHT",CONSEQUENT,AFIRMATION) 
    Database.append(regla_Blanco) 
    
    regla_GrisClaro = fuzzyRULE()  
    regla_GrisClaro.addProposition("SATURATION","ZERO",ANTECEDENT,AFIRMATION) 
    regla_GrisClaro.addProposition("VALUE","HIGH",ANTECEDENT,AFIRMATION) 
    regla_GrisClaro.addProposition("GRAY_TONE","L_G",CONSEQUENT,AFIRMATION) 
    Database.append(regla_GrisClaro) 
    
    regla_GrisOscuro = fuzzyRULE() 
    regla_GrisOscuro.addProposition("SATURATION","ZERO",ANTECEDENT,AFIRMATION) 
    regla_GrisOscuro.addProposition("VALUE","MEDIUM",ANTECEDENT,AFIRMATION) 
    regla_GrisOscuro.addProposition("GRAY_TONE","D_G",CONSEQUENT,AFIRMATION) 
    Database.append(regla_GrisOscuro) 
     
    regla_Negro = fuzzyRULE()
    regla_Negro.addProposition("VALUE","LOW",ANTECEDENT,AFIRMATION) 
    regla_Negro.addProposition("GRAY_TONE","BLK",CONSEQUENT,AFIRMATION)
    Database.append(regla_Negro)

    # --------------------------------------------------
    # IMAGEN
    # --------------------------------------------------
    # image_filename = "cvImages/pump.jpg"
    # image_filename = "cvImages/cc.jpg"
    # image_filename = "../cvImages/Colorwheel.png"
    image_filename = "cvImages/color_chart.png"
    # image_filename = "cvImages/color_chart_2.png"

    # image_filename = "../cvImages/colorTest1.jpg"
       
    img = cv2.imread(image_filename)
    if img is None:
        print("Error: No se encontró la imagen en la ruta especificada.")
        return    

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV_FULL)
    hue_rescale = 360.0/255.0 
    
    height, width = hsv.shape[:2]
    output_img = np.zeros_like(img)
    
    # Mapa de colores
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
    print(f"\nProcesando imagen píxel por píxel ({height*width} píxeles)...")
    
    for y in range(height):
        for x in range(width):
            h, s, v = hsv[y, x]
            valores_hsv = [h * hue_rescale, float(s), float(v)]
    
            rule, activ = evaluate_values_in_rule_db(valores_hsv)
    
            if rule is None or activ <= 0:
                continue
    
            for c in rule.consequent:
                out_var = Output[c.idVar]
                out_label = out_var.fuzSet[c.idSet].label
    
                if out_label in color_map:
                    output_img[y, x] = color_map[out_label]
    
    # --------------------------------------------------
    # RESULTADOS
    # --------------------------------------------------
    cv2.namedWindow("Imagen Original", cv2.WINDOW_NORMAL)
    cv2.imshow("Imagen Original", img)
    cv2.namedWindow("Segmentacion Difusa Mejorada", cv2.WINDOW_NORMAL)
    cv2.imshow("Segmentacion Difusa Mejorada", output_img)
        
    cv2.waitKey(0)
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()