from collections import Counter
import re

def blend(words, strategy='most_common', threshold=0.5, preserve_clusters=True):
    """
    Blend multiple words into one.
    
    Args:
        words: List of input words
        strategy: 'most_common', 'weighted', or 'phonetic'
        threshold: Minimum ratio of words that must contribute (0.0-1.0)
        preserve_clusters: Try to keep consonant clusters intact
    """
    cleaned = [w.strip().lower() for w in words if w.strip()]
    if not cleaned:
        return ""
    
    # Detect if words use IPA or Latin script
    has_ipa = any(char in ''.join(cleaned) for char in 'ɑəɛɔɪʊθðʃʒŋ')
    
    result = []
    max_len = max(len(w) for w in cleaned)
    
    for i in range(max_len):
        letters = [w[i] for w in cleaned if i < len(w)]
        
        if len(letters) < len(cleaned) * threshold:
            break
        
        # Strategy selection
        if strategy == 'weighted':
            # Weight earlier positions more heavily
            weight = 1.0 / (i + 1)
            counter = Counter(letters)
            best = max(counter.items(), key=lambda x: (x[1] * weight, -ord(x[0])))[0]
        elif strategy == 'phonetic':
            # Prefer consonants over vowels for robustness
            vowels = set('aeiouáéíóúàèìòùäëïöüāēīōūæœ' + 'ɑəɛɔɪʊ' if has_ipa else '')
            counter = Counter(letters)
            consonants = [(ch, cnt) for ch, cnt in counter.items() if ch not in vowels]
            if consonants:
                best = max(consonants, key=lambda x: (x[1], -ord(x[0])))[0]
            else:
                best = max(counter.items(), key=lambda x: (x[1], -ord(x[0])))[0]
        else:  # most_common
            counter = Counter(letters)
            best = sorted(counter.items(), key=lambda x: (-x[1], x[0]))[0][0]
        
        result.append(best)
    
    blended = "".join(result)
    
    # Optional: simplify clusters
    if preserve_clusters and not has_ipa:
        # Reduce triple+ consonants to doubles
        blended = re.sub(r'([^aeiou])\1{2,}', r'\1\1', blended)
    
    return blended

def suggest_variants(words, count=5):
    """Generate multiple blend variants using different strategies."""
    variants = {}
    
    strategies = [
        ('most_common', 0.5, 'Balanced blend'),
        ('most_common', 0.3, 'Longer blend (relaxed)'),
        ('weighted', 0.5, 'Weighted by position'),
        ('phonetic', 0.5, 'Phonetically robust'),
        ('most_common', 0.7, 'Shorter blend (strict)'),
    ]
    
    for strategy, threshold, desc in strategies[:count]:
        result = blend(words, strategy=strategy, threshold=threshold)
        if result and result not in variants:
            variants[result] = desc
    
    return variants

def phonetic_distance(word1, word2):
    """Simple measure of phonetic similarity."""
    if not word1 or not word2:
        return 0
    matches = sum(1 for a, b in zip(word1, word2) if a == b)
    return matches / max(len(word1), len(word2))

def analyze_blend(original_words, blended):
    """Show how the blend relates to original words."""
    print(f"\n  Blend: {blended}")
    print("  Analysis:")
    for word in original_words:
        similarity = phonetic_distance(word.lower(), blended)
        print(f"    vs '{word}': {similarity:.1%} similar")

def main():
    print("╔════════════════════════════════════════╗")
    print("║   Conlang Word Blender v2.0            ║")
    print("╚════════════════════════════════════════╝\n")
    
    print("Enter reference words (one per line, ENTER on empty line to finish):")
    entries = []
    while True:
        inp = input("> ").strip()
        if inp == "":
            break
        entries.append(inp)
    
    if not entries:
        print("No words entered.")
        return
    
    print(f"\n Input: {', '.join(entries)}")
    print("─" * 50)
    
    # Generate variants
    variants = suggest_variants(entries, count=5)
    
    print("\n Suggested blends:")
    for i, (variant, description) in enumerate(variants.items(), 1):
        print(f"\n  {i}. {variant}")
        print(f"     └─ {description}")
        
        # Show similarity to inputs
        avg_sim = sum(phonetic_distance(e.lower(), variant) for e in entries) / len(entries)
        print(f"     └─ Avg similarity: {avg_sim:.1%}")
    
    # Interactive selection
    print("\n" + "─" * 50)
    choice = input("\nSelect a variant (1-5) or press ENTER for #1: ").strip()
    
    if choice.isdigit() and 1 <= int(choice) <= len(variants):
        selected = list(variants.keys())[int(choice) - 1]
    else:
        selected = list(variants.keys())[0]
    
    print(f"\nFinal blend: {selected}")
    analyze_blend(entries, selected)
    
    # Export option
    export = input("\nSave to file? (y/n): ").strip().lower()
    if export == 'y':
        filename = input("Filename (default: blend.txt): ").strip() or "blend.txt"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"Input words: {', '.join(entries)}\n")
            f.write(f"Selected blend: {selected}\n\n")
            f.write("All variants:\n")
            for variant, desc in variants.items():
                f.write(f"  {variant} ({desc})\n")
        print(f"✓ Saved to {filename}")

if __name__ == "__main__":
    main()
