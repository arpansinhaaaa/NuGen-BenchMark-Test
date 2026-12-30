# Hackathon Playbook

> DRAFT — needs Arpan review. Drafted from Arpan Sinha's public writing at https://www.mrsinhaaaa.in/blog/how-to-organise-a-24-48-hour-hackathon (December 11, 2026) and https://www.mrsinhaaaa.in/blog/how-to-run-a-hackathon-in-7-days (November 29, 2026).

## What a product-focused hackathon is

A product-focused hackathon is a time-boxed build event where your product is the raw material. Participants get a problem space, your documentation, credits on your platform, and somewhere between 24 and 48 hours to build something that works. You get to watch people who have no internal context try to use what you shipped.

The reasons companies run these events cluster into four motives, and most programmes serve two of them badly by trying to serve all four:
- **Acquisition and awareness**: developers who have never heard of the product leave knowing how it feels to build with it.
- **Adoption and feedback**: teams integrate the API, hit the rough edges, and tell you where the documentation lies.
- **Community**: a repeatable pool of developers who come back for the next edition and bring others.
- **Talent and prototypes**: a live audition for hiring, and occasionally a prototype worth taking further.

The scale is real. Amazon and AWS have run more than 45 hackathons since 2016 and drawn over 140,000 participants. The nine Alexa Skills challenges since 2017 put more than 2,000 projects into the Skills Store. Devpost alone listed 1,200+ hackathons and 1.4 million new users in 2023. IBM's Master the Mainframe, run with AngelHack, reached more than 25,000 developers in 154 countries and grew a Slack community by 4,000+ members.

The benefits that survive the recap video are duller and more useful. Your documentation gets fixed by people who had no choice but to read it. Your support queue gets a preview of the questions the next cohort will ask. Your roadmap gets evidence from outside the building. Your hiring pipeline gets candidates you can watch working under a deadline.

## 24 hours or 48 hours?

Pick 24 hours when the product is one API, the problem is narrow, and the room already writes code for a living. A single day compresses decisions, which is useful when the challenge is a thin slice of your platform.

Pick 48 hours when most participants have never touched the product. The extra day buys onboarding time, a second integration pass, and sleep. It also doubles venue, food and overnight staffing costs, and it is where most first-time organisers lose control of the schedule.

Atlassian has run its internal version, ShipIt, as a 24-hour sprint since 2005 and reached its 60th edition in January 2025. The constraint is the point: a day forces teams to ship something rather than plan something.

## Decide what the hackathon is for before anything else

Write this sentence down and finish it: "This hackathon is a success if we ______." AngelHack, which runs these programmes for developer-tool companies, makes client teams complete that exercise before any logistics decision, because developer relations wants community, product wants API usage and HR wants hires, and all three will judge the same weekend by different numbers.

| Objective | What it changes about the design |
| --- | --- |
| Product awareness | Reach and storytelling matter more than depth; a broad theme and a big room |
| Adoption | Credits, starter kits, and integration inside the judging rubric |
| Real-world testing and feedback | A required feedback field, a prize for the best report, engineers reading it on Monday |
| Developer community | An alumni channel, repeat editions, and champions with named roles |
| Talent and prototypes | A hiring track and a clear IP agreement |

## The 7-day hackathon structure

A seven-day hackathon works when the four decisions are made before you announce: the goal, the audience, the format and the judging criteria. Then a six-week countdown handles promotion, sponsors, mentors and logistics.

- **Day 1: Kickoff.** Explain the problem, the rules, the rubric, the submission requirements and the feature freeze date. Say the freeze date on day one.
- **Days 2-4: Build.** Daily checkpoints, one named chaser for silent teams, mentors published with names, expertise and hours.
- **Day 5: Feature freeze.** Participants: three real users, fix the demo path, stop adding features. Organisers: pulse check, deadline policy in writing, and a deadline announced an hour before the real one, which is MLH's scheduling trick. Milestone: a demo you can record in one take.
- **Day 6: Submit.** Public repo, README that runs, a 2 to 4 minute demo video, and an honest note on what existed before the event. Organisers freeze scope, assign judges, open every link, play every video. A Devpost submission needs a story, built-with tags, a public video and a repo URL, so build the template around that.
- **Day 7: Demo day.** Four minutes of demo, three minutes of questions. One timekeeper who is allowed to be unpopular, independent scoring, deliberation away from participants, winners announced, every team thanked by name, feedback collected before people leave the room.

## Who owns what

Seven jobs exist whether or not you have seven people: event lead, operations, technical coordination, community and communications, mentor coordination, partnerships, and volunteers. Three people can carry them. One takes operations and technical, one takes communications and mentors, one takes partnerships and the lead role.

One name per decision. If two people own it, nobody does. Keep judging separate from participant support, because the person answering a team's questions should not be scoring that team. Keep the tool count low: one tracker, one chat, one submission platform, one calendar. Adding a tool mid-week costs more than any feature it provides.

## Making the week survivable

- **Beginners**: say no experience is needed, then give them a first task that does not require reading the whole codebase. Have a person whose only job is welcoming people, and a labelled help desk.
- **Team formation**: a public board where people say what they bring and what they need. Solo hackers should see who else is solo.
- **Documentation**: one page, updated daily, with links that currently work. Most support questions are about a link that changed.
- **Mentors**: publish names, plain-language expertise and hours. "Ask in the channel" is not a support model on its own.
- **People who are stuck**: triage into technical, scope, rules and personal. Name who handles each, and acknowledge before you solve.
- **Expectations**: what wins, what does not, who owns the IP, whether the repo stays public.
- **People who do not win**: a showcase page, a certificate that says something true, and one specific sentence from a mentor. A generic certificate is a receipt.

## Mentors, judges and a rubric

Recruit people who already teach: tutors, teaching assistants, alumni, then industry engineers. Ask for one two-hour shift on one date with a link. "Would you mentor?" gets a polite maybe. "Thursday, 7 to 9pm, Python and deployment, here is the channel" gets a yes or a clean no.

Brief mentors in writing, one page: the tracks, the criteria, what they may and may not do, who to escalate to. The line that matters is the one about not building the project for the team, because a helpful mentor with an hour to spare can take a project over and leave the team unable to explain it.

Judges need a mix: a domain expert, someone who ships products, and someone from the community. All-sponsor panels produce all-sponsor winners, and the room notices.

| Criterion | Weight | What a judge should be able to point at |
| --- | --- | --- |
| Problem understanding | 20% | A named user, a specific problem, evidence someone was asked |
| Technical implementation | 20% | The core feature works live, and the code runs from the README |
| Practical usefulness | 15% | Who would use it, and what changes for them |
| Creativity | 15% | One approach that is not the obvious first solution |
| User experience | 10% | A new user completes the main action unaided |
| Completion | 10% | The definition of done, met and demonstrable |
| Presentation | 10% | The demo shows the working thing, and the team can answer questions |

Four rules make judging defensible: publish criteria and weights before the event; anonymise the first round so judges see the project before the institution; have judges score independently, then discuss; and stack-rank, where each judge names a top three for 3, 2 and 1 points, which normalises generous and strict judges alike.

Then check the winners before you announce them. MLH's cheating check assumes most anomalies are beginners making mistakes, so one large commit proves nothing. Look for work that predates the event, pushes after the deadline, or a team that cannot explain its own code.

## Sponsors and money

Sponsors fund developer events for reach, product adoption, hiring and brand. Write the ask in their terms. "Help us run our event" is a favour. "Three hundred students build on your API this week, you get a workshop slot and a prize track judged by your engineers" is a proposal someone can approve.

A prospectus is two or three pages with three tiers. MLH caps the top tier at 25% of your total budget; Hack Club's Daydream guide recommends making it more than half. The first is diversification, the second is a single anchor sponsor. Neither survives a company that says no, so keep a contingency. For shape, AstonHack published tiers of £1,500, £1,000 and £500.

Send the first email as plain text, with no links, attachments or images, because corporate filters treat them as phishing. Then a call, a proposal, a deadline, and written confirmation of what each side delivers and when.

Illustrative budget for a small online event with 100 to 150 participants:
- Prizes: ₹60,000 (about $700). Credits are cheaper for the sponsor and more useful to the team.
- Platform and submissions: ₹0. Devfolio and Devpost both offer free organiser tooling.
- Starter kit, design, site: ₹8,000.
- Swag for finalists: ₹15,000. Send it after demo day.
- Mentor and judge thank-yous: ₹10,000. The reason people come back.
- Contingency: ₹12,000. Roughly 10 to 15%; you will spend it.

## What goes wrong

| What happens | What it looks like | What you do |
| --- | --- | --- |
| Low registrations | The announcement lands in a community that has seen four events this month | Start with your own community, get three partners to share it, set a cancel date |
| No-shows | Half the registered teams never appear | Plan for double, confirm a week out, release unconfirmed spots |
| Silent teams | A team stops posting on day three and nobody notices until day six | Daily checkpoint, one named chaser, a written withdrawal policy |
| Mentor no-shows | The roster says four, the channel has one | Over-recruit by a third, confirm 48 hours before, keep backups |
| Technical failure | The platform dies in the last hour, or a video will not play | Offline fallback, link checker, a buffer hour, one person on support |
| Sponsor changes | A promised prize disappears in week two | Written confirmation with dates, contingency line |
| Judging disputes | A team believes the criteria moved | Criteria published early, conflicts declared, a complaint window |

Two that do not fit a table. Headcount: the Bogotá hub prepaid catering for 40 through Sunday without planning for drop-off and ended up with more food than people. Capacity: three people running seven days are each doing two to four hours a day on top of their jobs, for at least two weeks including preparation. If nobody agreed to that number in advance, the event gets run by whoever cannot say no.

## After demo day

The evidence on what happens next is specific enough to act on. A study of 73 hackathons and 592 projects found that teams with diverse skills were 71% less likely to abandon their project, that matched skills cut abandonment by 53%, and that winning predicted short-term continuation rather than long-term. A survey of 12 health hackathons across India, Uganda and the USA found 30.3% of projects made progress after a year, 15 teams formed companies, and teams raised $64 million. A corporate programme in six African countries abandoned 65% of 20 projects, mostly for want of financing and skill fit.

So plan the follow-up before the event: an alumni channel, a showcase page, a clear next step for every team, and a feedback loop into product. A hackathon that ends at demo day is a weekend. A hackathon with a follow-up is a community.

## Metrics to track

- Registrations, confirmed teams, and actual attendance.
- Submissions that run from the README.
- Integration depth: how many teams used the core API or product.
- Feedback reports received and acted on.
- Mentor and judge show rates.
- Teams that continue after demo day.
- Repeat participants and alumni who return as mentors.
