
from PIL import Image
import json
from collections import Counter
import math


def rgb_to_hex(rgb):
    return "#{:02x}{:02x}{:02x}".format(rgb[0], rgb[1], rgb[2])


def get_dominant_colors(image_path, num_colors=10):
    img = Image.open(image_path)
    img = img.convert("RGB")
    pixels = list(img.getdata())
    
    # Contar a frequência de cada cor
    color_counts = Counter(pixels)
    
    # Ordenar por frequência e pegar as top N
    dominant_colors = color_counts.most_common(num_colors)
    
    return [
        {
            "rgb": color,
            "hex": rgb_to_hex(color),
            "count": count
        }
        for color, count in dominant_colors
    ]


def analyze_image(image_path):
    img = Image.open(image_path)
    
    width, height = img.size
    
    dominant_colors = get_dominant_colors(image_path)
    
    return {
        "image_path": image_path,
        "dimensions": {
            "width": width,
            "height": height
        },
        "dominant_colors": dominant_colors
    }


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) &lt; 2:
        print("Uso: python extract_image_visual_identity.py &lt;caminho_da_imagem&gt;")
        sys.exit(1)
    
    image_path = sys.argv[1]
    
    try:
        result = analyze_image(image_path)
        
        print("=== Identidade Visual Extraída da Imagem ===")
        print(f"\nCaminho: {result['image_path']}")
        print(f"Dimensões: {result['dimensions']['width']} x {result['dimensions']['height']}")
        
        print("\n--- Cores Dominantes ---")
        for i, color in enumerate(result['dominant_colors']):
            print(f"{i+1}. {color['hex']} ({color['rgb']}) - {color['count']} pixels")
        
        with open("image_visual_identity.json", "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        print("\n✅ Resultado salvo em image_visual_identity.json")
        
    except Exception as e:
        print(f"Erro: {e}")
        sys.exit(1)

