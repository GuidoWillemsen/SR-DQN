import numpy as np


def guido_step_demand(num_episodes: int, cycles: int = 36, low: int = 4, high: int = 8, switch_after: int = 4):
    """
    Demand pattern (Guido):
      - cycles 0..(switch_after-1): demand = low   (first 4 cycles)
      - cycles switch_after..(cycles-1): demand = high
    """
    base = np.full(cycles, high, dtype=int)
    base[:switch_after] = low
    return np.tile(base, (num_episodes, 1))


if __name__ == "__main__":
    # Keep these aligned with your experiment settings
    cycles = 36                  # 0..35 inclusive (Ttest=35)
    train_episodes = 60100       # match --maxEpisodesTrain if you use 60100
    test_episodes = 50           # match your test batch size

    print("Generating Guido demand arrays...")
    train_demand = guido_step_demand(train_episodes, cycles=cycles)
    test_demand = guido_step_demand(test_episodes, cycles=cycles)

    # Save exactly where main.py expects them for --demandDistribution=2
    np.save("data/demandTr2.npy", train_demand)
    np.save("data/demandTs2.npy", test_demand)

    # Transparent printout
    print("\nDemand pattern (single episode) as array:")
    print(train_demand[0])

    print("\nQuick check:")
    print("  First 10 cycles:", train_demand[0, :10])
    print("  Last 10 cycles: ", train_demand[0, -10:])

    print("\nSaved files:")
    print(f"  data/demandTr2.npy  shape={train_demand.shape}")
    print(f"  data/demandTs2.npy  shape={test_demand.shape}")
