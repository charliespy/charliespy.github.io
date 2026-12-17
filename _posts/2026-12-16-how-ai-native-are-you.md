---
title: "How AI-native are you?"
description: "A ladder for how much of your work you hand to AI, and a 2x2 for whether you're still thinking while it works."
tags: [ai, learning]
unlisted: true
card_kicker: "How AI-native"
card_title: "are you?"
card_art: /assets/img/posts/ai-ladder/four-boxes-card.svg
---
*It's a weird time in software: you're only limited by your own creativity.*

## "My work doesn't really need AI"

My mom uses a free chatbot. Once it confidently gave us the wrong subway directions, because the free version couldn't check a live map. When I asked why she didn't use a better model for more of her work, she shrugged: "I guess my work doesn't really need it."

It's easy to smile at that. But plenty of us in tech make a different version of the same mistake. We'll have an agent build an entire feature, then spend 20 minutes digging through Slack for why we made the decision it was built on. AI is all over our code and almost nowhere else in our day. Or the opposite: we hand over the code and quietly stop thinking about it.

[I'm a Forward Deployed Engineer](/blog/what-does-an-fde-actually-do/), so finding where AI fits in other people's work is my job. This post is a map you can use on yourself: a ladder for how AI-native you are based on how much of your work you hand to AI, and a few ideas for reaching the next level.

## The AI-nativeness ladder: how much do you hand over?

The levels measure how much of the work you hand over, not what you use AI for.

- **Level 1: Search box.** Ask, get an answer, leave. This is where my mom is.
- **Level 2: Helper.** You do the work and AI does pieces of it: "fix this function", "make this email less blunt." The difference from level 1 is that AI works on your stuff, not just your questions: you paste in your code or draft, and what comes back goes into something you're making.
- **Level 3: Delegator.** You hand over the whole task and review the result: "implement this ticket", "turn these statements into a budget." How well the tasks are completed depends on how well you write their specs. The difference from level 2 is that you stop doing the work yourself: you define the goal and judge the result, and the steps in between are AI's.
- **Level 4: AI-first.** Before doing anything, at work or not, you ask whether AI should do it. The jump isn't harder tasks, it's coverage: AI reads the project planner, writes the executive summary and emails it to the team, then plans your caffeine cutoff around your sleep.
- **Level 5: Manager.** It runs without you asking: background agents, scheduled jobs, several agents in parallel. You decide what to hand out and judge what comes back. Addy Osmani, senior engineer at Anthropic, calls this going from [conductor to orchestrator](https://addyo.substack.com/p/conductors-to-orchestrators-the-future), and warns about [the orchestration tax](https://addyosmani.com/blog/orchestration-tax/): agents are cheap, your review attention isn't.

## The trap: are you still thinking?

The ladder only measures how much you hand over. The second question is whether you're still thinking while it works. The x-axis is how much the AI does. The y-axis is how much you keep thinking.

<figure class="four-boxes-figure">
{% include posts/ai-ladder-four-boxes.svg %}
<figcaption>Four ways to use AI</figcaption>
</figure>

Partner isn't the best box just because it's top-right. Tool, partner and mirror are all good ways to work, and the right one depends on the task. Only the oracle is a trap.

- **Tool** (bottom right): grunt work you can verify, like turning meeting notes into an owner/deadline table. Debating it would waste time, and checking takes a minute.
- **Partner** (top right): decisions that are yours, where you want new input. "Here's my plan. Argue against it." A tool would decide for you, and a mirror wouldn't bring the angle you missed.
- **Mirror** (top left): the thinking has to be yours, like prepping for a raise conversation with the AI playing your manager. If it wrote your answers, you'd walk in with its words.
- **Oracle** (bottom left): asking "what should I do?" and doing whatever it says. I think it's a trap that's easy to slide into, because the answers sound so sure. Addy Osmani calls it [cognitive surrender](https://addyosmani.com/blog/cognitive-surrender/). For engineers, it looks like approving the agent's diff because the tests passed.

Every level of the ladder can be done in either row. The same agent run is a tool job if you read the diff, and an oracle if you rubber-stamp it.

## The top of the ladder

I don't think the level above Manager is "AI runs my whole life." Again, that'd risk being "Oracle-like." I think it's when AI makes you think better, not just faster. You hand off the boring parts as a tool, argue with it as a partner on the parts that matter, and aim higher than you used to, because the ceiling moved.

For me, that looks like this. My entire workflow is built on AI. A set of scheduled agents does recurring jobs for me in the background. For software, my coding agent turns my rough idea into a detailed run plan before any code is written: what I really want, what're the acceptance criteria, what to iterate on, and when to stop and ask me. I review the plan, then a background agent builds it, reviews its own work, and hands back a PR and a running preview.

When I have an idea, I brainstorm it with the agents too. But I never blindly follow what they recommend. A lot of the time, AI recommends things I don't quite understand. When that happens, I make it explain until I do, and only then make the call.

Learning how to best use AI is like learning how to best use fire. Use it everywhere, and it can cook your dinner and heat your house. Stop watching it, and it burns the house down.
