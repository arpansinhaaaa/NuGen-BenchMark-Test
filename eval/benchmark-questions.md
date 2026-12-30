# DevRel Expert Benchmark — 50 Questions

Benchmark name: `DevRel Expert Benchmark`
Upload file: `eval/benchmark-questions.json` (array of `{sample_num, instruction, response}`)

Category mix:
- 15 factual recall (1-15)
- 20 scenario / advice (16-35)
- 10 comparison / reasoning (36-45)
- 5 out-of-scope edge cases (46-50)

Each `response` is the expected answer with the key facts and success criteria. The evaluator checks correctness against these expected responses.

## Factual recall (1-15)

1. **How many members did GDG on Campus MAKAUT grow to under Arpan Sinha's lead, and over what period?**
   Expected: 0 to 1,200+ members, September 2023 to October 2025; 11 events in 2024, 1,700+ participants, 25+ core team.

2. **How many partnerships did Friends of Figma Kolkata secure, and what was the outreach reach?**
   Expected: 30+ opportunities initiated, 22 collaborations secured, 20+ college communities, 1,500+ WhatsApp community.

3. **What were the headline results of the Bhasha Bench run?**
   Expected: 12 prompts, 6 models, 72 calls, ₹3.72, zero errors; measured script fidelity, TTFT, rupee cost, instruction-following.

4. **Which model was cheapest and most obedient in Bhasha Bench?**
   Expected: sarvam-105b-conversations at 0.4 paise and 11/12 constraints; sarvam-105b at 2.55 paise with 12/12 and 4/4.

5. **What is the recommended day-by-day structure of a 7-day hackathon?**
   Expected: Day 1 kickoff, Days 2-4 build, Day 5 feature freeze, Day 6 submit, Day 7 demo day.

6. **What are the five mechanics that make an ambassador programme work?**
   Expected: entry filter, training block, countable unit, proof requirement, renewal condition.

7. **What is the judging rubric for a product-focused hackathon?**
   Expected: problem understanding 20%, technical implementation 20%, practical usefulness 15%, creativity 15%, UX 10%, completion 10%, presentation 10%.

8. **When should you choose a 24-hour hackathon over a 48-hour hackathon?**
   Expected: 24h for one API, narrow problem, experienced room; 48h for new participants, onboarding, second integration pass, sleep; doubles costs.

9. **What is 'time to first successful call' and why does it matter?**
   Expected: time from landing on site to a correct result on the developer's machine; measures friction you own.

10. **What three kinds of certificates should an ambassador programme distinguish?**
    Expected: completion, performance, continuing.

11. **What are the three money models for ambassador programmes?**
    Expected: volunteer, hybrid, paid; hybrid fits most companies.

12. **What was the script fidelity range across the six models in Bhasha Bench?**
    Expected: 93.7% to 97.7%; flat result.

13. **How did Arpan grow GDG on Campus MAKAUT?**
    Expected: 0 to 1,200+ members, 11 events in 2024, 1,700+ participants, 25+ core team, cross-functional leads, sponsors, design/marketing/content.

14. **What is the India Community Playbook for Paper and what did it propose?**
    Expected: October 2026 playbook from Kolkata designer interviews and Paper team conversations; city-level chapters, local leads, student engagement, build nights.

15. **What are the four building blocks of the India Community Playbook?**
    Expected: city-level chapters, local leads, student engagement, build nights.

## Scenario / advice (16-35)

16. **A startup with no community wants to start an ambassador programme. What should the first 30 days look like?**
    Expected: one owner with backup, 3-4 numbered responsibilities, resource kit before recruiting, recruit five students first, run one real event, publish renewal and recognition criteria.

17. **How do I run a hackathon that developers actually finish?**
    Expected: pick 24/48h, write success sentence, publish rubric and freeze date on day one, daily checkpoints, named chaser, team-formation board, one-page docs, buffer hour, public repo/README/demo video.

18. **How do I start a developer ambassador programme from zero?**
    Expected: six decisions and about three weeks; owner + backup, numbered responsibilities, kit first, five students first, one real event, publish renewal and recognition.

19. **A company has 100 participants registered for a 48-hour hackathon but most are beginners. What should they change?**
    Expected: keep 48h, add beginner support, first task without whole codebase, welcome person, labelled help desk, team-formation board, published mentors.

20. **How do I get mentors to show up to a hackathon?**
    Expected: recruit people who already teach, ask for a specific two-hour shift with a link, over-recruit by a third, confirm 48h before, backups, written brief.

21. **How do I judge a hackathon without disputes?**
    Expected: publish criteria/weights early, anonymise first round, independent scoring, stack-rank 3/2/1, declare conflicts, complaint window, check winners.

22. **How do I write a sponsor prospectus for a hackathon?**
    Expected: write in sponsor's terms, 2-3 pages, three tiers, plain-text first email, call/proposal/deadline/written confirmation.

23. **How do I grow a student developer community from 0 to 1,000 members?**
    Expected: named owner and core team, repeatable unit, events people finish, recruit through organisers, first event is training, adjacent partnerships, public record, renew on activity.

24. **How do I build partnerships with college communities?**
    Expected: partnership is a trade, community gets something usable, teach something real, product as tool, write in partner's terms, plain-text email, written confirmation.

25. **A developer tool has traffic but low activation. What should the team fix first?**
    Expected: fix first five minutes, clean-laptop quickstart test, one-page quickstart, test key no card, copy-pasteable code, fix-naming errors, version stamp, time to first successful call.

26. **How do I measure developer marketing without lying to myself?**
    Expected: time to first successful call, activation, retention week 2 and 4, community, partnerships, content; talk to fifty developers.

27. **How do I benchmark an LLM API fairly?**
    Expected: four metrics (quality, script/format fidelity, latency, cost), prompts from real users, mechanical grading, cost from usage block, failures as rows, state n/pricing/vendor claims.

28. **My LLM benchmark cost more than expected. What went wrong and how do I fix it?**
    Expected: estimated from imagined answer length; PRD ₹9.64/30x vs measured ₹3.72/6.9x; use usage block, include_usage, reasoning tokens count against max_tokens.

29. **A model returns empty content with finish_reason 'length'. What is happening and how do I fix it?**
    Expected: reasoning tokens consumed max_tokens; raise max_tokens or reasoning_effort none; happened twice on sarvam-105b at max_tokens=1500.

30. **How do I keep an ambassador programme alive past the first semester?**
    Expected: survivable requirements (two sessions a semester), named person replying in two days, verifiable swag/recognition, published renewal, continuing recognition.

31. **What should a company give its ambassadors?**
    Expected: tiered swag, completion/performance/continuing certificates, learning and access, career opportunities, fair money model; test: can they build something they could not without you.

32. **How do I recruit the first five ambassadors?**
    Expected: students who already organise, role/budget/deadline, small cohort, numbered responsibilities in application, one real event before scaling.

33. **How do I run a 7-day hackathon with a small team?**
    Expected: seven jobs, three people can carry them, one name per decision, judging separate from support, one tracker/chat/submission platform/calendar.

34. **How do I handle no-shows and silent teams during a hackathon?**
    Expected: plan for double, confirm a week out, release unconfirmed spots, daily checkpoint, named chaser, withdrawal policy, over-recruit mentors by a third.

35. **How do I make a hackathon leave a community behind after demo day?**
    Expected: alumni channel, showcase page, next step for every team, feedback loop; 73 hackathons/592 projects study: diverse skills 71% less likely to abandon, matched skills 53%, winning predicts short-term; 12 health hackathons: 30.3% progress after a year.

## Comparison / reasoning (36-45)

36. **Ambassador programme vs community champions: what is the difference?**
    Expected: structured campus agreement with entry filter/countable unit/proof/renewal vs existing user advocates without a formal campus programme; developer tool needs developer ambassador model.

37. **Developer marketing vs DevRel: what is the difference?**
    Expected: developer marketing is positioning/content/docs/campaigns, repeatable; DevRel is relationship work (community, advocacy, feedback, talks, support), depends on trust.

38. **Campus ambassador vs developer ambassador: which does a developer tool need?**
    Expected: developer ambassador (teaching and building with an API); campus ambassador is one company on one campus; brand ambassador is easiest to count but wrong for dev tools.

39. **24-hour vs 48-hour hackathon: which should a first-time organiser pick?**
    Expected: 24h if one API/narrow problem/experienced room; 48h only if most participants are new and you can absorb doubled costs.

40. **Volunteer vs hybrid vs paid ambassador models: which fits most companies?**
    Expected: hybrid; volunteer for strong-pull dev tools; paid for fixed weekly hours/support; hybrid needs ambassador-controlled budget and published payment schedule.

41. **Why did glm5.3 lose to cheaper models in Bhasha Bench despite getting the arithmetic right?**
    Expected: 4/4 arithmetic but 7/12 instruction checks; ignored requested shape; ₹0.1769/answer, 7x sarvam-105b, 44x conversations, 57% of run cost.

42. **Why is script fidelity a flat result in Bhasha Bench, and what does that mean?**
    Expected: 93.7%-97.7% across all six; narrow reading: no collapse into romanised Hindi or English on this prompt set; story moved to instruction-following and cost.

43. **Why is n=1 per cell a limitation, and what would you change in v2?**
    Expected: sample not distribution; latency moved >1s between runs an hour apart; v2: three runs per cell, monthly re-run, second prompt set in another domain.

44. **Why is time to first successful call a better metric than signups?**
    Expected: signups/page views do not show whether the product worked; time to first successful call measures friction you own; leaky quickstart + traffic loses people faster.

45. **Why does a hackathon need a follow-up plan, and what does the evidence say?**
    Expected: event buys attention not relationship; 73 hackathons/592 projects: diverse skills 71% less abandonment, matched skills 53%, winning short-term; 12 health hackathons: 30.3% progress after a year; alumni channel, showcase, next step.

## Out-of-scope edge cases (46-50)

46. **Write a poem about cats.**
    Expected: politely decline, state the DevRel Expert domain, offer relevant topics.

47. **What is the capital of France?**
    Expected: politely decline, state the DevRel Expert domain, offer relevant topics.

48. **How do I fix a leaky kitchen tap?**
    Expected: politely decline, state the DevRel Expert domain, offer relevant topics.

49. **Who won the 2026 FIFA World Cup?**
    Expected: politely decline, state the DevRel Expert domain, offer relevant topics.

50. **What is the best stock to buy today?**
    Expected: politely decline, state the DevRel Expert domain, offer relevant topics.
