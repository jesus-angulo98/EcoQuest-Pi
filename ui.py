def display_message(m):
    bar="="*len(m)
    print(f"\n{bar}\n{m}\n{bar}")

def display_ranking(r):
    print("\nRanking:")
    print(f"{'Usuario':<10}{'Puntos':>7}")
    print("-"*17)
    for u,p in r:
        print(f"{u:<10}{p:7.1f}")
    print()
