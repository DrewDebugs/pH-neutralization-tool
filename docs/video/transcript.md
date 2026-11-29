# Video transcript

Video: https://youtu.be/o7qd1ESr0rk  
Source: YouTube's automatic captions, as pasted by the student (2026-11-29). Unedited: spoken
words and caption mis-hearings (e.g. "costic" for caustic, "Ruth herwitz" for Routh–Hurwitz)
are kept as they are. Only the duration text YouTube adds after each timestamp was removed.

**0:01** Hello everybody. This is my AI project on why PH control is so hard. For this project, the AI wrote the code. So  
**0:10** Claude Opus 5.5 and that was then later compared to two different AIs. So it was  
**0:18** compared to Gemini on auto and then it was also compared to Muse AI and I'll talk more about those later. But yeah,  
**0:26** the the main my main part was to provide prompts to the AI of what I want and to verify uh sources.  
**0:39** So this AI project about why pH control is so hard has to do with um  
**0:48** industries that have to get rid of waste water, but they have to neutralize the waste water before they get rid of it.  
**0:54** And so basically as you're adding costic,  
**1:01** you see how this is going up slowly right here. So you're adding costic and then eventually you get to three  
**1:09** cost or three pH and then it just starts to jump up  
**1:16** and it's very hard to control that because within  
**1:22** very little costic added you have a jump from 3 pH to 7 pH and then to 10 pH and  
**1:32** then it smooths back out And this is the titration um graph. So as you can see here, the  
**1:42** point between 3 and 7 pH is basically vertical. So it makes it really hard for um control.  
**1:54** So, it actually jumps 5,000 times um rise in process gain from pH3 to pH7  
**2:05** when the reagent flow only changes by 10%.  
**2:09** And that's a 0.06% gap between the Ruth herwitz limit and the full nonlinear simulation.  
**2:20** So, the three reasons why PH control is so hard is like I said the cliff and how  
**2:29** um only 0.02% more costic causes the jump from 6 pH to  
**2:38** 8 pH and it's basically just a vertical line.  
**2:47** So a little trickle can move a whole unit. So a process gain is about at pH7  
**2:54** the process gain is about 60,000 pH per meters cubed per hour which is roughly  
**3:02** uh 17 milliliters per hour of costic shifts and then the stable window collapses.  
**3:11** So the Ruthwitz the largest stable controller gain falls  
**3:17** 5,000 times from the set point 3 to 7. A tuning that is safe at pH4 is violently  
**3:25** unstable at pH7. This makes it incredibly difficult for us to control the pH.  
**3:32** So here's um one tank versus two stage tanks. So you see here at about  
**3:42** It's about 60 minutes to 70 minutes when it finally stays in spec and the  
**3:50** gain is I mean the pH is bouncing around till about 60 to 70 minutes.  
**3:59** But at two stage you can control that second stage a lot easier.  
**4:13** when you know that um you let's say you have like right here you have one tank at four pH and the other one you want at  
**4:22** seven. So the set point for the four tank has a pH of two coming in and it's going to stay at four. And then from the  
**4:30** four to seven it's a lot easier to keep it in bounds for the second stage tank.  
**4:38** So it actually just stays in spec the whole time only varying a little bit.  
**4:47** So what can you do with it? There's equilibrium from a change a charge balance. There's titration curve and process gain. There's one to three  
**4:56** stirred tanks in series. And then there's animated disturbance response. There's the Roth heritz stability.  
**5:06** And then there's staging design helper.  
**5:12** So how it works is we're going to track what reactions can't change. We're going to solve for  
**5:19** the pH algebraically. We're going to linearize and apply R and then we're going to design around it.  
**5:27** So I'm going to talk a little bit about the theory now.  
**5:31** And every equation used in this tool is next to its code. So right here we have the  
**5:40** set point at SP and then that's going into the controller and then we have the process or the PI controller.  
**5:51** So the process integral controller and that's um transfer function is KC and  
**5:59** that goes to the NAOH valve and that's one over  
**6:05** um towel V S + one which is the transfer function for the valve and then we have  
**6:12** the tank which is KP over to S + one that's the transfer function for the tank and then the  
**6:20** disturbance transfer function going into the controller over here and then that's  
**6:26** all in the feedback to um the pH probe plus the dead time and  
**6:35** this is for the controller loop for one stage and this all  
**6:43** so here we have the variables we have the re reaction invariance So per tank  
**6:51** we have A equals total chloride, B equals total sodium and W equals total acetate.  
**7:00** And the reason that we actually keep track of the total chloride and total sodium is because neutralization moves H  
**7:07** around, but it can't um it can't like N  
**7:13** and Na and Cl have to be balanced.  
**7:20** in the system.  
**7:22** So, pH is calculated from them not integrated which removes the stiffness  
**7:30** which is an H+ balance would have near uh PH7. So, why a valve lag? A tank in  
**7:38** first order plus a probe in first order under P only control is a second order  
**7:45** loop stable for every KC greater than zero. So Ralph gives no upper limit.  
**7:52** Real loops always have a third lag or dead time.  
**7:56** So we're going to set TALV equal to um zero and the tool and the limit becomes infinity.  
**8:08** lags divided by chemistry.  
**8:11** Um that's going to give us exactly as fat it's going to show us the route  
**8:20** limit that which shrinks exactly how fast the slope grows while the pu doesn't change at all.  
**8:29** So some assumptions is 25 degrees Celsius ideal solution.  
**8:36** Um we have the activity coefficient equals 1. We have the KW and the Ka  
**8:44** values. And then we also HCl and NaOH are fully uh dissociated.  
**8:52** We have each tank is perfectly mixed CSTR with constant volume.  
**8:59** We have influent contains no sodium.  
**9:03** We have pH probe equals first order lag.  
**9:09** And then we have the valve which is delivered flow from the controller output through a first order lag.  
**9:20** And then we have no CO2 exchange, no precipitation and no temperature effects.  
**9:27** So these are the equations that were used in building the tool. We have the fraction of acetic acid ionized. Acetic  
**9:35** acid is a weak acid only and is a weak acid and the only part it gives up is  
**9:40** H+. So the alpha is the fraction that  
**9:47** has um present as acetate which is a minus is near zero in strong acid and  
**9:55** near one in base which is exactly 0.5 when pH equals pKa.  
**10:04** So we have the charge balance which is electro neutrality. We have water is electrically neutral. Um total positive  
**10:13** charge H+ and Na+ equals total negative charge which is O minus C minus and acetate.  
**10:22** And G is positive minus negative. The correct pH is the one that makes G0.  
**10:33** So then we have solving the charge balance by bisection.  
**10:39** B section. Try the middle of the range of a range. Keep the half that contain the answer and repeat. Because G always  
**10:47** decreases as pH rises, there is exactly only exactly one answer. And having an  
**10:56** 18 pH unit range about 38 times pin, it pins it down to 10 to the minus 10.  
**11:08** We have the buffer capacity and that is how much of a strong base it takes to raise the pH by one unit.  
**11:21** We have the mixing influent with reagent and that is a component balance where the influent and the cost extremes meet.  
**11:35** So we have the equivalence ratio and that's the moles of base added equals the moles of acid present. So costic  
**11:41** flow divided by influent flow equals acid concentration divided by costic concentration.  
**11:50** We have the process gain equals slope of the titration curve. And this is how much pH changes per unit of extra costic  
**11:59** flow which that's the slope of the titration curve.  
**12:07** We have tank balances on reaction and variance plus valve lag. So each part of  
**12:14** the system has lag and So yeah, every block in the controller  
**12:23** is a fixed lag except for the tank and that deals directly with the titration curve.  
**12:31** So we had the pH probe lag and like I said  
**12:40** every um lag is fixed except for in the tank. So the pH probe black does not  
**12:49** read instantly. It its readings creep toward the true pH with time constant.  
**12:56** So of course as dead time and delays the signal further the  
**13:03** formula is the exact solution for one time step.  
**13:10** Uh the pi controller with valve limits and anti- windup. So the controller  
**13:16** compares the set points with measured pH um and the air and sets costic flow  
**13:24** equals bias plus the um pi controller transfer function times  
**13:31** the air plus the accumulated air over the lag and the P part reacts to the  
**13:37** current air. The I part removes any leftover offset. the output is clipped between zero and the valve's maximum.  
**13:49** So when you linearize the first order process transfer function.  
**13:57** So what this equation is saying is close to steady state a small change behave like simple first order systems. The pH  
**14:05** responds to a step in costic flow like tank filling with constant um lag.  
**14:12** Equals V over Q scaled by the gain KP.  
**14:23** The transfer function with the pad A dead time.  
**14:29** The whole loop as a block multiplied together.  
**14:33** And that is the valve lag times the tank times the probe lag times the dead time.  
**14:40** And the dead time is not the ratio of polinomials. So the one one pad a approximation  
**14:48** replaces it with one that is approximately  
**14:55** the Ralphet array. Um a table built from characteristic polomials coefficients with simple cross multiple rule.  
**15:10** And then we have ultimate gain P only no dead time closed form for a P  
**15:17** controller. The three lags valve tank and probe. Roth gives a closed formula.  
**15:24** The loop is stable with KC KP less than  
**15:29** um A1 A2 / A3 minus one. at the limit uh  
**15:35** kcu it oscillates forever with period pu um ultimate gain with dead time. So  
**15:44** that's the p plus r plus bisection the dead time polomial is fourth order.  
**15:53** So instead of a formula, the code tries KC values using RT as a yes no stability  
**16:00** test and has the gap until it finds a limit.  
**16:04** The oscillation frequently then comes from the S squared row of the router array.  
**16:16** The Ziggler Nicholas PI tuning.  
**16:19** This is a classic tuning rule to find the gain at which the loop just  
**16:25** oscillates and its period when then uses 45% of that gain and integral time of pu  
**16:36** / 1.2 the valve rangeability and resolution  
**16:43** for one stage. So the rangeability is how far the costic valve must turn down.  
**16:50** Um the resolution is the smallest change in flow as percent of the valve's maximum that moves the outlet from bottom to the top of its pH band.  
**17:04** And that's the theories behind the tool. So now I'm going to go to tool.  
**17:14** So if we see here we have one tank at pH7.  
**17:19** So this would be the hardest case to solve. And like I talked earlier is like 60 seconds to find the time.  
**17:34** If you see here the process gain for one um set point  
**17:41** for one stage one set point is 5.97 * 10 4th.  
**17:49** So let's change tank 1's volume to 100.  
**18:08** And then let's change change this down.  
**18:21** Change back to 10.  
**18:34** So you can see here it's going to the more volume you have  
**18:41** it's going to take a lot more time for the pH to balance out if it ever does.  
**18:46** So time outside of the set point is 96%.  
**18:54** But then less volume run.  
**19:00** Less volume also causes other issues like um trying to balance it out and keep it within spec.  
**19:11** So we go back to volume 10.  
**19:24** We up the NaCCl concentration.  
**19:30** You notice how it causes it's about the same amount of time to get all within spec, but it fluctuates a  
**19:38** lot more and it takes longer to flatten out. And also the process gain uh at stage one set point is 1.2 * 10  
**19:48** 5th now. So it got way bigger and the time outside of set point outside the set point actually became less.  
**20:02** So we'll up the maximum valve flow to one.  
**20:10** Uping the maximum valve flow flow to one actually decreased the time outside of the set point, but  
**20:18** it takes longer for it. Seems like it takes longer for it to flatten out and it reed the process gain.  
**20:37** Let's change the set point to like 7.5.  
**20:48** If you look at that, it's about the same amount of time it took to get there.  
**20:53** Less time outside the set point. And  
**20:59** what if we want to set point six even less time outside this set point and  
**21:08** it takes less time to get everything within spec.  
**21:24** So down here we have a titration curve where you can see the pH and the equivalence and then the stage one set point and where that's at on the curve.  
**21:35** So like let's say if I actually wanted this to be three really easy that just stays um within  
**21:45** like the spec the set point. So, and you can see that's before the vertical line.  
**22:00** We also have right here the process gain versus pH. And then we have a closed loop for pH.  
**22:07** And then we have the reagent flow and the stable um KC range versus a set  
**22:14** point. And then a linear analysis of each stage. And then we also have a design helper that helps you design one  
**22:24** stage design or two-stage design or three-stage design and see its feasibility based on your ranges, your  
**22:31** influent ranges in your valve capabilities and also like each design stage which comes from up here.  
**22:42** So, I'm gonna show you. We already went uh talked about how it was easier to keep  
**22:50** the last um tank in series in range and that the time outside the set points  
**22:58** a lot lower and the process gain at stage one is 119. That is significantly lower.  
**23:18** Now you see if we have three tanks this uh process gain stays about the same but it spends literally zero time  
**23:25** outside the set point and it creates the most stable that we can have for this situation.  
**23:39** So yeah, that's just some of the things you can do with this um tool. There's so much that you can do with it and I can't get into all of it, but it's pretty neat and handy.  
**23:50** So now we have the AI process and this is Claude Code wrote the plan, the model, and the test for this website  
**23:58** from my prompts. I made the decisions and verified the sources against the books and I also had other AIs review the work. Everything below is the  
**24:07** project logs and stuff that happened. So these are all the prompts  
**24:14** and everything that um I talked about with all the different AIS.  
**24:24** Here's the model comparison.  
**24:27** So side by side, there's all the details down here too, but I'm just going to go over the side by side because it's like a summary.  
**24:38** So the side by side, uh, Claude Code's role was to build everything. Muse critique one reviewed the brief. Muse  
**24:46** critique 2, um, reviewed the implementation, and then Muse also harnessed it, wrote the tool to compare the two builds.  
**24:57** uh was given and then a uh the Gemini in auto model  
**25:04** independently build then review plus the comparison.  
**25:11** So there was no findings by Claude that changed the project.  
**25:18** Uh Muse critique one found two. So it found the equal total volume across design in the pro black domain. And it  
**25:25** found um one medium plus four minor and they're all fixed with tests and then  
**25:32** the harness adopted into the repository and CL  
**25:39** and that improved. So its critique was the one fix the Ralph epsilon made scale  
**25:48** independent with the test plus one state limitation from its build two ideas adopted buttons wait for Python to like  
**25:58** load and then close form reagent flow and corrected as a test.  
**26:04** Oh, that was the Gemini. That's what Gemini did. That was its finding.  
**26:10** Uh, claims that did not hold up. 16 mistakes were caught either from the test me or the ais.  
**26:21** So, solve IVP is stiff and not reactive re not with reaction variance.  
**26:30** It fixes A and B for the ring def default do not work. And then it missed  
**26:39** a planted gain formula bug. Expected values use the same formula. And then  
**26:46** the creek was the critique from Gemini was nothing wrong. It builds its build  
**26:53** bias ignored the set point. dead time skips the probe lag and it stated test output 10 pass was wrong four failed.  
**27:05** So what I gained from this was basically  
**27:11** Muse was is a lot um better of a model than Gemini and the critique through Muse actually  
**27:20** helped the claude code become better and improve my website. The Gemini on the other hand was  
**27:28** um it's more of like a quicker model. So it did produce the work a lot faster but it wasn't as accurate.  
**27:37** So I feel like once I ran through Claude Code and then Muse all the Muse critiques I had it do it  
**27:46** was in the best shape. And the Gemini was really just to experiment and see  
**27:52** like what giving an AI giving AI like nothing but the prompt and seeing what it does with it. And I had Claude compare that.  
**28:04** So what I learned from this experience was that obviously AI is fast but it has to be checked. And then  
**28:15** just stuff about how AI needs to makes confident mistakes and that you have to  
**28:22** either use your own checks or use another AI to run it through. Um, I learned a lot about GitHub and version  
**28:31** control, automation, and hosting. I had never done any of this before, and this is my first time messing around with AI coding.  
**28:42** Um, comparing AI models. This was really interesting because it really just showed each AI models like strengths and  
**28:49** weaknesses, and it definitely helped build up the project and make the project stronger.  
**28:58** And then I also learned a lot about the engineering and why pH control is hard and what helps. So things that I learned  
**29:07** about that was about how 5,000 times the pH the process gain rise about 5,000 times from pH3 to pH7  
**29:16** which is insane. in that like the stable controller from the Roth herwoods  
**29:22** shrinks by the same factor because KCU while the oscillation period depends on only the lags.  
**29:34** Um, and I learned things like having more than one tank in series helps control it and  
**29:43** stuff like that to have a workar around for that tight titration curve in that.  
**29:51** Um some references are all the different books and stuff used  
**29:59** and also it was Python compiled to web assembly and pio.org.  
**30:07** So, and that's what Claude Code used.  
**30:17** And yeah, so this is the video.  
**30:23** Thank you for watching. I hope you learned something about why pH control is so hard and how there's a lot of theory that goes into it and how  
**30:30** something like this tool could help um model or build even or design a system  
**30:39** for pH control. Thank you for watching.  
