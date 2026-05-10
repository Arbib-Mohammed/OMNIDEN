import asyncio
import logging
from src.controllers.search_orchestrator import SearchOrchestrator

# Show all logs in the terminal
logging.basicConfig(level=logging.INFO, format="%(levelname)s — %(name)s — %(message)s")

async def main():
    print("🚀 Démarrage du test de l'Orchestrateur (Exa -> Firecrawl -> Gemini)...")
    try:
        orchestrator = SearchOrchestrator()

        produit = "Samsung Galaxy S24"
        pays = "france"

        print(f"\n🔍 Recherche de '{produit}' en {pays}...")
        results = await orchestrator.run_pipeline(produit, country=pays)

        print("\n" + "=" * 60)
        print(f"🎉 EXTRACTION RÉUSSIE ! {len(results)} résultats trouvés :")
        print("=" * 60)

        # Sort by price (cheapest first)
        sorted_results = sorted(results, key=lambda r: r.price)

        for idx, r in enumerate(sorted_results, 1):
            print(f"\n{'─'*50}")
            print(f"🏷️  Résultat {idx} (Confidence: {r.extraction_confidence:.0%})")
            print(f"🛒 Boutique      : {r.source_name}")
            print(f"🔖 Marque        : {r.brand or 'N/A'}")
            print(f"📦 Produit       : {r.title}")
            print(f"🔢 Modèle        : {r.model_number or 'N/A'}")
            print(f"💰 Prix          : {r.price} {r.currency.value}")
            print(f"📦 Disponible    : {'✅ Oui' if r.is_available else '❌ Non'}")
            print(f"🔗 Lien          : {r.source_url}")
            print(f"🆔 ID (hash)     : {r.id[:16]}...")
            if r.specifications:
                print(f"🔧 Spécifications:")
                for k, v in r.specifications.items():
                    print(f"   • {k}: {v}")

        if len(sorted_results) >= 2:
            cheapest = sorted_results[0]
            most_expensive = sorted_results[-1]
            diff = most_expensive.price - cheapest.price
            print(f"\n{'='*60}")
            print(f"📊 Économie potentielle : {diff:.2f} {cheapest.currency.value}")
            print(f"   Moins cher chez : {cheapest.source_name}")
            print(f"{'='*60}")
            
        print("\n" + "=" * 60)
        print("🔍 JSON COMPLET DES RÉSULTATS POUR VALIDATION :")
        print("=" * 60)
        import json
        print(json.dumps([r.model_dump(mode='json') for r in sorted_results], indent=2, ensure_ascii=False))

    except Exception as e:
        print(f"\n❌ Erreur pendant le test : {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())
