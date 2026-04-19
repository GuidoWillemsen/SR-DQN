import os 
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pylab import *

# plotting 
def plotting(plt, data, colori, pltLabel):
	# plt.hold(True)
	
	for i in range (np.shape(data)[0]):
		plt.subplot(4,5,5*i+1)
		plt.plot(np.transpose(data[i])[0,:], np.transpose(data[i])[1,:],colori,label=pltLabel)
		plt.xlabel('Time')
		plt.ylabel('IL')	
		plt.grid(True)


		plt.subplot(4,5,5*i+2)
		plt.plot(np.transpose(data[i])[0,:], np.transpose(data[i])[2,:],colori, label=pltLabel)
		plt.xlabel('Time')
		plt.ylabel('OO')
		plt.grid(True)
		
		plt.subplot(4,5,5*i+3)
		plt.plot(np.transpose(data[i])[0,:], np.transpose(data[i])[3,:],colori, label=pltLabel)
		plt.xlabel('Time')
		plt.ylabel('a')
		plt.grid(True)
		
		plt.subplot(4,5,5*i+4)
		plt.plot(np.transpose(data[i])[0,:], np.transpose(data[i])[5,:],colori,label=pltLabel)
		plt.xlabel('Time')
		plt.ylabel('OUTL')
		plt.grid(True)

		plt.subplot(4,5,5*i+5)
		plt.plot(np.transpose(data[i])[0,:], -1*np.transpose(data[i])[4,:],colori,label=pltLabel)
		plt.xlabel('Time')
		plt.ylabel('r')
		plt.grid(True)

	return plt
	
def savePlot(players, curGame, Rsltdnn, RsltFrmu, RsltOptm, config, m):
	node1 = config.node1
	node2 = config.node2
	node3 = config.node3
	#add title to plot
	if config.if_titled_figure:
		if config.NoHiLayer==2:
			plt.suptitle("Game No="+str(curGame)+";" + str(config.agentTypes.count("srdqn"))+ " SRDQN Agents; SRDQN nodes="+str(node1)+
			"-"+str(node2)+ "; sum SRDQN=" + str(round(sum(Rsltdnn),2)) + "; sum Strm=" 
			+ str(round(sum(RsltFrmu),2))  +"; sum BS=" +  str(round(sum(RsltOptm),2))+ "\n"+
			"Ag SRDQN="+str([round(Rsltdnn[i],2) for i in range(config.NoAgent)])+
			"; Ag Strm="+str([round(RsltFrmu[i],2) for i in range(config.NoAgent)])+
			"; Ag BS="+str([round(RsltOptm[i],2) for i in range(config.NoAgent)]), fontsize=12)
		elif config.NoHiLayer==3:
			plt.suptitle("Game No="+str(curGame)+";" + str(config.agentTypes.count("srdqn"))+ " SRDQN Agents; SRDQN nodes="+str(node1)+
			"-"+str(node2)+"-"+str(node3)+ "; sum SRDQN=" +  str(round(sum(Rsltdnn),2))  + 
			"; sum Strm=" +  str(round(sum(RsltFrmu),2))  +"; sum BS=" +  str(round(sum(RsltOptm),2))+"\n"+
			"Ag SRDQN="+str([round(Rsltdnn[i],2) for i in range(config.NoAgent)])+
			"; Ag Strm="+str([round(RsltFrmu[i],2) for i in range(config.NoAgent)])+
			"; Ag BS="+str([round(RsltOptm[i],2) for i in range(config.NoAgent)]), fontsize=12)
					
			
	#insert legend to the figure
	# insert legend INSIDE the page (avoid clipping)
	# ----- GLOBAL LEGEND (collect from all subplots) -----
	handles = []
	labels = []

	for ax in plt.gcf().axes:
		h, l = ax.get_legend_handles_labels()
		handles.extend(h)
		labels.extend(l)

	# remove duplicates (important!)
	by_label = dict(zip(labels, handles))

	plt.figlegend(
		by_label.values(),
		by_label.keys(),
		loc='lower center',
		ncol=4,
		frameon=True
	)


	# improve spacing
	plt.subplots_adjust(top=0.85, bottom=0.08, wspace=0.5, hspace=0.6)

	# make the canvas bigger so plots are readable
	plt.gcf().set_size_inches(18, 12)

	# prevent axis scale and labels from getting cut
	plt.tight_layout(rect=[0, 0.05, 1, 0.95])

	# save with tight bounding box (THIS fixes missing scale issue)
	out_file = os.path.join(config.model_dir,'saved_figures', str(curGame) + '-' + str(m) + '.pdf')
	plt.savefig(out_file, format='pdf', bbox_inches='tight', dpi=300)

	print("figure saved:", out_file)

	plt.close(curGame)


def plotBaseStock(data, colori, pltLabel, curGame, config, m):
	plt.figure(104, figsize=(12, 8), dpi=80, facecolor='w', edgecolor='k')	
	plt.plot(range(len(data)), data, colori, label=pltLabel)
	plt.xlabel('Time')
	plt.ylabel('Order-up-to level')
	plt.grid(True)
	plt.savefig(os.path.join(config.model_dir,'saved_figures/') + "dnnBaseStock" + str(curGame)+ '-' + str(m)+'.pdf', format='pdf')
	print("base stock figure"+str(curGame)+ '-' + str(m)+".pdf saved in folder \"saved_figures\"")
	plt.close(104)
