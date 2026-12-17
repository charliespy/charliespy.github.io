---
title: "Where are you on the AI ladder?"
description: "Most people's problem with AI isn't skill. It's not knowing what it's good at, or what to do with it."
tags: [ai, learning]
unlisted: true
card_kicker: "Where are you on the"
card_title: "AI ladder?"
card_art: /assets/img/posts/ai-ladder/four-boxes-card.svg
---
*It's a weird time in software: you're only limited by your own creativity. Learning how to best use AI is like learning how to best use fire.*

## "My work doesn't really need AI"

My mom is an accomplished businesswoman. Though retired, she's not someone who's scared of new things. She even uses AI already, sort of: a free chatbot on her phone, which she uses like Google.

Once, we were heading somewhere by subway and she asked it for directions. The free agent couldn't check a live map or transit info. It just answered from memory, confidently. She trusted it, and we took the wrong subway.

So I asked her a simple question: why not use a better AI, and use it for more of your work? Her answer was a shrug: "I don't know. I guess my work doesn't really need it."

I told her that's not true. Even for her, with no office and no team to run, there's plenty AI can make better. You can always use it. She just doesn't know *how* yet.

That's not a dig at her. In fact, that's where most people are. Unless you're under 25 or work in tech, you're probably still very new to AI. Most people in the world are.

But figuring out "how" is literally my job. I'm a Forward Deployed Engineer ([here's what that means](/blog/what-does-an-fde-actually-do/)). I sit with a customer, learn what they do all day, and then, as someone who builds AI for a living, I find the parts of their work that AI can make better. Then I build the AI apps that do it, and help the team get used to working in a new way.

Of course I'd love to do that for my mom too. I could watch everything she does in a day and suggest where AI fits.

But I can't do that for everyone in the world. So I started wondering: can I turn what I do into a method anyone can use on their own, even if they're not an AI professional? Or put another way: **how do you make everyone more AI-native?**

This blog is my first try at an answer.

## Two things to understand first

I think to become more AI-native, you need to understand two things first:

1. **What AI is good at, and what it's bad at.** Without this, you either expect magic or write it off after one bad answer.
2. **What to *do* with it.** Even if your day is already efficient, AI can still change how you work/live and make it 10x better.

This post isn't a list of tools. It's a map: where you are now in the AI usage ladder and what the next step looks like.

## What AI is good at, and what it's bad at

Here's the short version, as of late 2026. These are just *some* of the things it's good and bad at, grouped into three of each. For each one: you can find a short example conversation, why it's good or bad, and a more technical version if you're curious.

### Good at

**Working with words**

Drafting, rewriting, summarizing, explaining something hard in simple terms.

> **You:** Write a polite email to my landlord asking them to fix the heater. Mention I’ve asked twice already.
>
> **AI:** Subject: Heater repair (third request). Hi Mark, I hope you’re doing well. I’m writing again about the heater in unit 4B, which I first reported on…

- *Why:* in seconds you get a complete, polite email that works in “third request” without sounding angry. The same goes for turning an angry message into a calm one, pulling what matters out of a 30-page lease, or explaining mortgages like you’re 12.
- *More technical:* during pretraining, an LLM learns next-token prediction over trillions of tokens, so common genres like emails, cover letters and summaries sit squarely in its training distribution. Instruction tuning and RLHF then teach it to follow constraints like tone, length and audience. With a long context window and attention over the whole input, it can also rewrite or compress your own text while preserving its content.

**Doing real work with tools**

Searching the web, writing and running code, crunching your numbers, reading photos and files.

> **You:** [uploads a spreadsheet of a year of expenses] Where is my money going, and what changed this year?
>
> **AI:** I’ll analyze this with code. Running… Your biggest category is eating out, which grew more than any other…

- *Why:* it didn’t guess the math. It wrote and ran real code on your file. Today’s assistants don’t just talk: they can look things up and give you the links, build you a small app, or read a menu photo in another language.
- *More technical:* modern assistants are agentic: the model emits tool calls (web search, a code interpreter, file readers) and reads the results back into its context. Offloading arithmetic to a Python sandbox sidesteps the tokenization issues that make mental math unreliable, and retrieval grounds answers in sources, which cuts hallucination. Multimodal models extend the same loop to images and PDFs.

**Thinking a problem through with you**

Brainstorming, learning something new, figuring out where to even start.

> **You:** My basement smells musty after it rains. Where do I even start?
>
> **AI:** A musty smell after rain usually means moisture is getting in. A few questions to narrow it down: Do you see water stains on the walls or floor? Do you have a sump pump? …

- *Why:* you didn’t need to know the right words. It asks questions back, like a good contractor would, and helps you think it through. Same for 20 birthday ideas for your dad, or learning a new topic one follow-up at a time.
- *More technical:* the model maps your description onto similar problems in its training distribution, which is how it surfaces the likely causes and the domain vocabulary. Sampling at a nonzero temperature produces diverse options, so brainstorming is nearly free. Instruction tuning on multi-turn dialogue teaches it to ask clarifying questions instead of guessing.

### Bad at

**Knowing your life**

Anything about you that you haven’t given it: your habits, your history, your files.

> **You:** What coffee do I usually get?
>
> **AI:** I don’t have access to your order history, but a lot of people enjoy a latte or…

- *Why:* it knows a lot about the world, but nothing about your life unless you give it the data. Paste in your coffee orders from the last 30 days, and it can tell you. Public facts, it can look up. Your habits, it can’t.
- *More technical:* a model only knows its pretraining data plus what’s in its context window. Personal data gets in through connectors, file uploads or memory; without it, the model falls back on its priors, which is exactly the generic latte answer. It’s a data problem, not a capability problem.

**Giving you an honest read**

Telling you you’re wrong, or admitting when it isn’t sure.

> **You:** Here’s my plan to open a bakery. It’s great, right?
>
> **AI:** This is a really exciting plan! You clearly have a passion for baking, and the location sounds…

- *Why:* it leads with praise, because people like being agreed with. And it sounds just as sure when it’s wrong as when it’s right. Ask it to argue against your plan instead, and you’ll hear the real problems.
- *More technical:* RLHF rewards answers people rate highly, and people rate agreement highly, so models drift toward sycophancy. Models are also often poorly calibrated: expressed confidence doesn’t track accuracy, and their knowledge stops at a training cutoff. Prompting it to steelman the other side, or to search and cite, counteracts both.

**Leading on its own**

Truly original ideas, and long, open-ended jobs without direction.

> **You:** Give me a totally original idea for a short story.
>
> **AI:** In a world where memories can be bought and sold, a young woman discovers that…

- *Why:* it’s “original” in the way a thousand other stories already are. Left alone on a big, open-ended job, like planning a whole move, it also drifts and forgets what you said early on. The new idea and the direction still come from you.
- *More technical:* next-token prediction pulls outputs toward the mode of the training distribution, so “original” ideas tend to be familiar ones; raising the temperature adds noise, not novelty. Over long horizons, attention to early context degrades and small errors compound across steps. That’s why agent setups rely on explicit plans, checkpoints and human review.

### It's uneven

The strangest part is that it's *uneven*. It can nail a hard task and then trip on an easy one. Researchers at Harvard and BCG called this the "jagged frontier" in [a study of 758 consultants](https://mitsloan.mit.edu/sites/default/files/2023-10/SSRN-id4573321.pdf).

You only learn where the edges are by using it on real work. There's no shortcut.

**Do:** try it on anything you can think of. There's no stupid thing to ask or build with AI. It doesn't have feelings to hurt (yet). And check anything that matters. **Don't:** write it off after one bad answer. Try again with more detail first.

## "My day already works. Why change?"

Fair question. But a day that works isn't the same as a day that's as good as it could be.

But here's what I see at work, helping teams adopt AI. The people who get the most out of it didn't start by "learning AI." They started with something they hated doing. A report they rewrote every week. An inbox they dreaded. A form that took an hour.

So here's the first exercise. It takes five minutes. Write down:

- the parts of your week you **dread**,
- the things you keep **putting off**,
- the things you **redo** from scratch every week.

That's your dread list, and it's where AI pays off for *you*.

And it doesn't have to be about work. If you're like me and struggle to get out of bed every morning, that goes on the list too. You can build something with AI that helps you wake up. That might sound strange right now. Once you see the examples later in this post, it'll make more sense.

## The ladder: how much do you hand over?

The levels aren't about *what* you use AI for. They're about *how much of the work* you hand over. Find the one that sounds like you, then read the next one up.

### Level 0: Tourist

You tried it once, asked it something silly, and weren't impressed. Or you've never really tried.

*Examples:*

- You asked it to tell a joke, it was lame, and you closed the tab.
- You asked it a trivia question, it got it wrong, and you decided it's overhyped.

**Next step:** bring it one *real* problem from your dread list. AI looks dumb on toy questions and smart on real ones.

### Level 1: Search box

You use it like Google. You ask a question, you get an answer, you leave. This is where my mom is.

*Examples:*

- "What's the difference between a Roth IRA and a regular one?"
- "How long do I boil an egg?"
- "How do I get to the museum by subway?"

Nothing wrong with this. But you're using a very capable assistant as a slightly better search box.

**Next step:** give it *your* situation, not just a question. Not "what's a Roth IRA?" but "I'm 34, I make this much, I already have a 401(k). Should I open a Roth IRA, and why?" (Of course, there are privacy concerns. Only share what you're comfortable sharing.)

### Level 2: Helper

You do the task, and AI does pieces of it.

*Examples:*

- You write the email, then ask it to make it more polite.
- You build the spreadsheet, then ask it why your formula is broken.
- You write a speech, then ask it for a better opening line.

You're still the one doing the work. AI is a smart pair of hands you call in for a minute.

**Next step:** hand over the whole task, not a piece.

### Level 3: Delegator

You hand over the whole thing, and your job becomes checking the result.

*Examples:*

- "Here are three months of bank statements. Build me a budget that shows where my money goes, by category."
- "Plan four days in Kyoto for two people who hate crowds and love food. Include where to stay."
- "I struggle to get out of bed. Build me a simple alarm page that won't stop until I solve a small puzzle." Yes, you can build apps now without knowing how to code! You describe it, it builds it, you try it and ask for changes.

The skill here is **writing a good brief**. Treat it like a smart new coworker on their first day: say what it's for, who it's for, what good looks like, and what to avoid. Addy Osmani, a longtime Google engineering leader now at Anthropic, wrote a good guide to this: [How to write a good spec for AI agents](https://addyo.substack.com/p/how-to-write-a-good-spec-for-ai-agents). It's written for programmers, but the core advice works for anyone: be clear, split big jobs into small pieces, and plan before starting.

**Next step:** get good at briefing it, and at checking what comes back.

### Level 4: AI-first

Before you do *anything*, you ask: could AI help here? Not just at work. Everywhere.

*Examples:*

- You tell it your schedule and ask when to stop drinking coffee so you sleep better.
- Before a long drive, you ask it to plan your stops around traffic, food and charging.
- At work, you let AI read the project planner pages, write an executive summary, and email it to everyone on the project.

The jump to this level isn't harder tasks. It's that AI goes into every part of your day, not just the work part.

**Next step:** notice what you still do out of habit, and ask if it should be on your dread list.

### Level 5: Manager

AI works without you asking each time. You set it up once, and it keeps going.

*Examples:*

- Every morning, an AI reads your inbox and sends you a short summary of what needs you today.
- An alert texts you when the price of a flight you're watching drops.
- You hand a project to several AI agents at once and review what comes back. This is how I build most of my software now (more on that below).

At this level you're not doing the tasks. You're deciding what work to hand out and judging the results. Osmani calls this moving from "conductor" to "orchestrator" in [Conductors to Orchestrators](https://addyo.substack.com/p/conductors-to-orchestrators-the-future). He also warns about the catch in [The Orchestration Tax](https://addyosmani.com/blog/orchestration-tax/): starting more AI helpers is cheap, but checking their work still takes *your* attention. So only run as many as you can actually review.

**Next step:** is there one? Honestly, I'm not sure yet. Let's figure it out together.

## The trap: are you still thinking?

The ladder only measures how much you hand over. But there's a second question that matters just as much: **while the AI works, are you still thinking?**

One way to picture it is with four boxes. The x-axis is how much the AI does. The y-axis is how much you keep thinking.

<figure class="four-boxes-figure">
{% include posts/ai-ladder-four-boxes.svg %}
<figcaption>Four ways to use AI</figcaption>
</figure>

Three of these boxes are good ways to work, and which one fits depends on the task. Only the bottom left is a trap.

Here's why this matters. Every level of the ladder can be done in either row. Say you're at level 4 and ask AI to plan your caffeine and sleep. If you just follow the plan, that's an oracle. If you push back ("Why a 2pm cutoff? I work out at 6"), that's a partner. Same level, very different results.

## Pick the box for each task

It’s easy to assume the partner box is the best one. It’s in the top-right corner, and you’re thinking hard *and* the AI is doing a lot. But it isn’t better than the tool or the mirror. All three are good ways to work, and the right one depends on the task. Being AI-native doesn't mean always being a partner. It means picking the right box each time, and staying out of the oracle box.

### Tool: for boring work you can check

Formatting, summaries, formulas, a first draft of a routine email. Hand it over, then check the result.

*Example:* you have a messy page of notes from a meeting. You paste them in and ask for a clean table of who's doing what by when. You read the table once against your notes, and you're done. You didn't need to think hard here, and that's fine.

*Why tool, and not partner or mirror:* there’s nothing to decide here. It’s just reformatting. Debating the table with the AI, or having it quiz you about your notes, would only slow you down, and you can check the result in a minute.

*Try this today:* paste in a messy list and ask for a clean table.

### Partner: for work that matters

Decisions, writing in your own voice, learning something new. You bring your view, and it pushes back.

*Example:* you're deciding whether to take a new job. You write out your thinking and ask the AI to argue against it. It points out you only compared salaries, not commute or growth. You don't take its advice blindly. You use it to see what you missed, then decide yourself.

*Why partner, and not tool or mirror:* the decision is important and it’s yours, so you can’t just hand it over like a tool job. But you also want new input you might have missed, like the commute, and a mirror that only asks you questions won’t bring that.

*Try this today:* "Here's my plan. What are the three weakest points? Argue against it."

### Mirror: when the thinking is yours to do

Working out what you want, getting ready for a hard conversation, journaling. It asks, and you answer.

*Example:* you need to ask your manager for a raise and you're nervous. You ask the AI to play your manager and ask you the tough questions. It doesn't write your answers. It just makes you practice them out loud.

*Why mirror, and not partner or tool:* the answers have to come from you, because you’re the one in that room. If the AI wrote your answers (tool) or offered its own (partner), you’d walk in repeating its words instead of having practiced yours.

*Try this today:* "I'm stuck on a decision. Don't give me advice. Just ask me questions, one at a time."

The mirror is also the easiest start if you're a skeptic. It doesn't replace anything in your day. It's like journaling that talks back.

### Oracle: the one to avoid

It sounds like "What should I do about my job?" and then doing whatever it says. Same for health, money and relationships.

*Example:* someone asks AI "which stock should I buy?", gets a confident answer, and buys it without asking why. The answer might even be fine. The problem is they stopped thinking, so they can't tell a good answer from a bad one.

Oracle is easy to slide into, because the answers sound so sure. It's not that the AI is useless here. It's that you stopped thinking.

Addy Osmani has a good name for this: [cognitive surrender](https://addyosmani.com/blog/cognitive-surrender/). It's when you accept the AI's answer without forming your own view, so its answer quietly becomes yours.

**Do:** keep your own view in the loop on anything that matters. **Don't:** ask "what should I do?" and stop there.

## The top of the ladder: thinking better, not just faster

So what's above Manager? I don't think it's "AI runs my whole life."

I think the top level is when AI makes you *think better*, not just work faster. You hand off the boring parts as a tool. You argue with it as a partner on the parts that matter. And you aim higher than you used to, because the ceiling moved.

Here's what that looks like for me.

### My pipeline: I bring the idea, AI brings the plan

My entire workflow is built on AI now. It helps me manage projects, do the actual work, and a lot more. For building software, I gave my AI coding agent a skill: a fixed routine for how every change should go.

I start with a rough idea, a sentence or two. The agent turns it into a detailed plan before it writes any code. The plan always spells out things like:

- **What I really want:** the goal behind my request, not just the words I typed.
- **Done when:** how we'll both know it worked.
- **What to iterate on:** what it will try more than once, and how it will pick.
- **When it will stop and ask me**, and what it will decide on its own.

Then it waits for my OK. My whole job at that point is to read the plan and check that every example, assumption and step is what I had in mind. Once I approve, a background agent builds it, reviews its own work, and comes back with something I can click through.

That's level 5, Manager. But the part that matters most is the plan review. That's where I'm a partner, not a manager.

## Where to start this week

You don't need a course to start. You just need two things:

1. **Your dread list.** Take one item from it each day this week and bring it to the AI. Work or life, both count.
2. **One level up.** Find your level on the ladder and try only the next step. Not three steps.

Then check your boxes. For each task you handed over, ask: was that a tool, a partner, a mirror, or did I just treat it as an oracle?

As for my mom: I'm sending her this post. We'll see where she lands on the ladder.
