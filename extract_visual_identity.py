
import asyncio
from playwright.async_api import async_playwright
import json

async def extract_visual_identity(url: str):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(url, wait_until="networkidle")
        
        # Extrair cores principais
        colors = await page.evaluate("""
            () => {
                const colors = new Set();
                const elements = document.querySelectorAll('*');
                
                elements.forEach(el => {
                    const style = window.getComputedStyle(el);
                    colors.add(style.backgroundColor);
                    colors.add(style.color);
                });
                
                return Array.from(colors).filter(c => c && c !== 'transparent' && c !== 'rgba(0, 0, 0, 0)');
            }
        """)
        
        # Extrair fontes
        fonts = await page.evaluate("""
            () => {
                const fonts = new Set();
                const elements = document.querySelectorAll('*');
                
                elements.forEach(el => {
                    const style = window.getComputedStyle(el);
                    const fontFam = style.fontFamily.split(',').map(f => f.trim().replace(/"/g, ''));
                    fontFam.forEach(f => fonts.add(f));
                });
                
                return Array.from(fonts).filter(f => f);
            }
        """)
        
        # Extrair títulos e textos importantes
        headings = await page.evaluate("""
            () => {
                const headings = {};
                ['h1', 'h2', 'h3', 'h4', 'h5', 'h6'].forEach(tag => {
                    const texts = Array.from(document.querySelectorAll(tag)).map(el => el.textContent.trim());
                    if (texts.length > 0) headings[tag] = texts;
                });
                return headings;
            }
        """)
        
        # Extrair logotipos e imagens importantes
        images = await page.evaluate("""
            () => {
                const imgs = Array.from(document.querySelectorAll('img'));
                return imgs.map(img => ({
                    src: img.src,
                    alt: img.alt,
                    width: img.width,
                    height: img.height
                })).filter(img => img.src && img.width > 20 && img.height > 20);
            }
        """)
        
        await browser.close()
        
        return {
            "url": url,
            "colors": list(colors),
            "fonts": list(fonts),
            "headings": headings,
            "images": images
        }

if __name__ == "__main__":
    url = "https://igabinete.com/"
    result = asyncio.run(extract_visual_identity(url))
    
    print("=== Identidade Visual Extraída ===")
    print(f"\nURL: {result['url']}")
    
    print("\n--- Cores Encontradas ---")
    for color in result['colors'][:20]:
        print(f"  - {color}")
    
    print("\n--- Fontes Utilizadas ---")
    for font in result['fonts']:
        print(f"  - {font}")
    
    print("\n--- Títulos e Estrutura de Texto ---")
    for tag, texts in result['headings'].items():
        print(f"  {tag.upper()}: {texts[0] if texts else ''}")
    
    print("\n--- Imagens/Logotipos ---")
    for img in result['images'][:10]:
        print(f"  - {img['alt'] or 'Sem alt'}: {img['src']}")
    
    with open("visual_identity.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    
    print("\n✅ Resultado salvo em visual_identity.json")

