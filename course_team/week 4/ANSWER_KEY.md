# Week 4 answer key

**Course team only.** Our finished version is in `finished/`. The trial is made up by `build_trial.py`, and tests check the figures below.

## The figures
| Figure | Ours | Common wrong answer |
|---|---|---|
| Letters written, sent, rejected, waiting | 40, 32, 6, 2 | |
| People who opened it | 4 | "4 people use it" |
| Using it in the first week, and the second | 3, then 1, by our definition | 4 in both, if opening counts |
| Average rating | 4.0, from 31 ratings | |
| Average without Carla | 3.2, from 17 ratings | |
| Changed before sending | 11 of 32, 34% | 11 of 40 |
| Rejected | 6 of 38 decided, 16% | 6 of 40 |
| Thank-yous sent within two weeks | 23 of 27, 85% | 28 of 32, with failed payments counted |
| Letters approved within 30 seconds of being opened | 8, all Carla's | |
| Hours saved in two weeks | 3.6: 24 letters at nine minutes. From the log, about 3.4 | 6.0 for 40 letters, 4.8 for 32 |

**Our definition of using it:** decided letters on at least two days that week. If one day is enough, Carla counts in week two, so 2 is also a good answer. Ask what they'd say about her.

## The people
| Person | What a good answer sees |
|---|---|
| **Ben** | The lowest average, 3.1, from the most real use. A low rating with a reason is the most useful thing in the file |
| **Carla** | On 12 January she wrote eight letters, then approved all of them between 16:51 and 16:54. Each was open for 7 to 12 seconds |
| **Grace** | Three of the six rejections are hers, and all say she phoned. They aren't about the letters |
| **Luke** | 33 visits, more than anyone's visits to the list. No letters |

## The query
On their own CRM the numbers depend on what they've clicked. The check uses made-up events: six letters opened, four approved, three sent. **Common mistake:** counting rows, so a letter opened twice counts twice.

## The handover
**The main thing to see:** the website, the database, the AI and its bill are all in the learner's own accounts. If the learner stops paying or loses interest, Brightwater loses its records and its page. A good answer gives each one an owner at Brightwater or its supplier, and a date.

**Staff should be told about the log.** The page shows figures by name, and Luke is their manager. Any reasonable rule about who sees names is fine.

## The Week 1 measures
| Measure | What the trial shows |
|---|---|
| Thank-yous within two weeks | 23 of the 27 sent. Nothing about gifts that never had a letter |
| Nobody contacted who asked not to be | Nothing. The results name no donors. Their Week 2 tests can show it |
| Staff time | 5.5 minutes a letter against 14.5, from Week 3. Only fair for letters somebody read |

## Version 1.2
Ours adds "I phoned instead" to the list and to each letter. It logs a call, closes any open letter and, if the person was waiting for thanks, marks the gift as thanked.

| Another good choice | What to look for |
|---|---|
| Warmer letters for people who have given for years | They tell the AI how long someone has given, without sending names, and read a few new letters first |
| Making it harder to approve without reading | It slows a careless approval without punishing Ben |

**Watch for** a donor who disappears from the list with nothing logged. Every way off the list needs a record.

## What to tell Luke
"Everyone's using it" isn't true. "We tried it for two weeks, it helped, and we've already improved it" is. A strong note doesn't name Carla or Grace, because Luke is their manager.
