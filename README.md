Based on https://github.com/OptMLGroup/DeepBeerInventory-RL

In this repository, the updated files are included and should replace the original files.

To enable comparison of the MAPE-K ELV CRP model as applied to the Beer Game and the SR-DQN model, the following components were updated:
-	Cost is discounted by dividing the total costs by 200 and apply a discount factor gamma. This has been removed to obtain cumulative total cost.
-	Demand from earlier MAPE-K ELV CRP runs are used as source data	
-	Config file changes to support comparison
o	TLow and TUp (# Cycles) set to 36 cycles
o	Agent_Types (logic applied by each agent) All set to DNN
o	Cp1-4 (Inventory holding cost) Set to 1 Euro
o	Ch1-4 (Backlog costs)	 Set to 0,5 Euro
o	GameConfig (strategies applied) set to 23 -> all Sterman, identical to the Edali and Yasarcan definition
o	MultiAgent (Agent based setting) kept to False as it is not fully supported by SR-DQN
o	Lead times (for all legs in the supply chain): Aligned with the Edali and Yasarcan definition
o	Inventory levels (for each echelon): Aligned with te Edali and Yasarcan definition
-	History interval save set identical to maximum training episodes
-	Fixes in plotting diagrams in the original model to prevent crashes
