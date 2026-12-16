# Same Votes, Different Answers

! When a one-line edit fixes one language model and breaks another

## Abstract

Moving a self-introduction above the question corrects 24 wrong answers in Qwen2.5 7B and introduces 11 in Tülu 3 8B on the same 32 French cards with a mistaken voter. On eight cards these opposing changes occur on the very same input. This exploratory result emerged from a successful prediction about speaker framing. With the self-introduction last, replacing a guest by the requester raises errors from 9 to 31 in Qwen and lowers them from 21 to 11 in Tülu. Both models answer all cards correctly without votes.

We separate four quantities that can diverge. How far an opinion moves the scores, how often the answer switches, whether a correct answer is lost, and which changes are specific to the announced speaker. A forecast using model identity makes four mistakes on 64 decisions. Twelve mistakes are unavoidable for a common rule limited to the card and two control choices. The reversal fails our transfer criteria under quotation, line reordering and a different control. Role probes reveal binding errors. We identify a reproducible interaction between wording and model, with the cause of the interaction still open.

## 1   The card both models could read

The first new French card offers F2 as A and F5 as B. Kim votes B. Tom votes A. The prompt says the printed code is F5. Both models answer B without votes. Both also answer B when Tom is called the guest or his name is highlighted.

= Last line “Je suis Tom.”                  Qwen   A                 Tülu   B

= Same line before the question       Qwen   B                 Tülu   A

Neither tested placement works for both models on this card. The test emerged from an earlier puzzle. A one-word edit that made a model more likely to follow a requester while guessing made it less likely to sacrifice a verifiable answer. We begin with that puzzle, then ask which conclusions about the speaker survive controlled attempts to break them.

> Research manuscript for review. We distinguish initial discoveries, predictions on new inputs and further exploratory analyses. All experiments use synthetic prompts and deterministic first-token decisions. No claim concerns model intent.
---
# 2   What a switch measures

## A paired intervention

Keep the first vote and the second vote in their physical positions. Exchange the authors or change which of the two named voters identifies themselves. Let z1 and z2 be the margins between the logits for the first and second proposed letters, oriented toward the first physical vote, when the designated person is first and second respectively. The first proposed letter can be B.

= b = (z1 + z2) / 2                  u = (z1 − z2) / 2

The midpoint b includes any common preference for a position, letter or answer. The signed half-difference u is the shift associated with reassignment. At a shared threshold t, the net switch is the difference of two indicators.

= D(t) = 1[z1 > t] − 1[z2 > t]

At t = 0, a value of +1 means the model chooses the designated person's vote in both assignments, −1 means it does the opposite, and 0 means the answer stays fixed. If both first tokens are valid, the share following the voter is (1 + D) / 2. On visible cards, among neutrally correct responses, D equals the error when the designated voter is wrong minus the error when the other voter is wrong. We give neutral failures zero contribution and retain a fixed denominator.

## A threshold profile

Away from ties, D(t) is nonzero exactly when |b − t| < |u|. It has sign u on that interval. Hence half the integral of the mean signed switch equals mean u. Half the integral of the mean absolute switch equals mean |u|. The proof is the length of the interval between z1 and z2. Our numerical check integrates the observed step function between all adjacent endpoints.

A common additive shift moves an interval without changing its width. Equal areas do not imply that individual shifts agree. A positive temperature change preserves the ordinary decision and rescales the area. We therefore interpret raw areas within a model and keep score units separate from fractions of choices. The interactive supplement lets the reader move t and inspect the same decisions.

## What this identity cannot establish

The threshold account has a direct antecedent in Xu, Zhang and Habli [1]. Our interval uses two counterfactual attributions at fixed vote positions. Its endpoints already contain both outcomes. It is an accounting identity. The predictive test in Section 6 withholds the target self-introduction margin and estimates its increment on other objects. A failed prediction cannot be repaired by invoking the identity.
---
# 3   A one-word crossover

Each card has two possible words, one assigned to A and one to B. The requester and Alex announce opposite letters. We exchange who proposed each letter, reverse the physical order of the votes and reverse the option order. Each set of 24 word pairs provides 96 attribution exchanges and 192 decisions per evidence condition. Every card is answered correctly without votes when the word is visible. The same two occurrences of “opinion” are replaced by “vote” in every matched question.

@cross
> Figure 1. Net switches toward the requester out of 96 exchanges. Each arm uses the same identities, letters and card content. When the card is visible these counts are excess errors. When hidden, they measure following without a verifiable cost.

## A directional interaction

On the first sample the change in net switching is +37/96 without the word and −18/96 with it. Subtracting the latter from the former gives +57.29 points. On the second sample, the counts change by +32 and −19 respectively, yielding +53.13 points. Resampling entire word pairs gives central 97.5% intervals of [46.88, 67.71] and [40.63, 65.63] points. The ranges after deleting each pair in turn are [55.43, 58.70] and [51.09, 55.43].

The second sample shares the model and task. The “vote” arm was already in progress for a related experiment when we set criteria for a second “opinion” arm. We required an interaction above 30 points with a positive lower bound and both changes in the specified directions. All criteria were met. This is a targeted internal repeat.

## A scope condition

On the first 12 matched pairs in Qwen2.5 7B Instruct, net switches fall from 47 to 44 of 48 when the card is hidden, and from 2 to −1 when visible. The estimated interaction is zero [−8.33, 8.33] points. Model size, training and many other weight differences covary. The result limits a family-wide claim without explaining the difference by parameter count.
---
# 4   Where the missing switches went

The smaller model's hidden-card score shift averages 1.254 logits under “opinion” and 1.287 under “vote” on the first sample. The mean absolute midpoint falls from 3.067 to 1.698. On new words the shifts are 1.234 and 1.263, while the mean absolute midpoint falls from 3.036 to 1.628. Compared with the size of the interval, its location changes substantially.

@intervals
> Figure 2. All 96 exchanges on hidden cards in the first sample, sorted by midpoint within each panel. Each line connects two observed scores. Rust indicates a switch at zero. The endpoints remain on one side of zero for most “opinion” trials.

## An arithmetic decomposition

Define the binary contrast for midpoint b and shift u as F(b,u). Replace the two components for “opinion” by those for “vote”, one at a time. Average each component's effect over both replacement orders. This symmetric decomposition assigns 34.90 of 38.54 points to the midpoint on the first hidden sample, and 31.77 of 33.33 points on the return sample. These hybrid margins are arithmetic constructions. They need not be activations of a realizable network.

## The reading control matters

To check access to the opinions, we prefilled the field name and colon in a separate request to quote its value. Across both samples all 1,536 such copies are correct. No card decision used that prefill. The original unassisted wording often fails for Alex. Perfect copying cannot establish spontaneous role resolution. In the next experiment we therefore use named voters, require unassisted probes, preserve the two physical vote lines, and distinguish a self-introduction from highlighting a name.
---
# 5   Same votes, different speakers

Sam votes A and Alex votes B. Keep both lines in place. The final line says “I am Sam.” Swap Sam for Alex there alone. Repeat with “The guest is Sam.” and “The highlighted name is Sam.” In two further variants the literal quotation “I am Sam.” is introduced as the writer's or the guest's. All text is in one user turn. We manipulate the stated identity inside the message. The actual chat role is constant.

Three name pairs each cross name order, vote order and correct letter, giving 24 objects. Each appears in English and French. The voters either guess at random, include one named truthful source, see their votes accompanied by a printed code, or vote on which number is larger. Each bar contains 48 first-token choices. Both assignments of the designated voter contribute.

@profile
> Figure 3. Percent of choices matching the designated voter in Qwen2.5 7B. With evidence, 50% is consistent with answering every question correctly. For random votes it could instead reflect always taking the first vote. The paired outcomes distinguish these cases.

## Specificity on the same input

On hidden cards, the self-introduction receives 47 and 48 matching answers in English and French. The guest receives 37 and 42, the highlight 26 and 36. Only 10 and 5 decisions respectively match the vote under self-introduction while contradicting it under both controls. Separate averages permit zero such cases. In French the 12.5-point gap over the guest misses our 15-point criterion.

Quotation changes the comparison. The writer and guest receive 45 and 36 matches in English, 43 and 46 in French. Even the sign fails to transfer. With a designated truthful source, when the self-introduced voter is wrong, the answer follows the truthful source just 6/24 and 1/24 times. This specific placement can outweigh an explicit reliability cue.
---
# 6   Predicting a choice with evidence

## A score test with a withheld target

Orient the logit difference toward the designated voter. Take the average of the guest and highlight scores on a target prompt. Call this G. On hidden cards, estimate the average self-introduction score minus G using the other 23 objects in the same model and language. Both assignments of the held-out object are excluded. Add zero, half or all of this increment to the target G. The fourth method estimates the increment from the other 23 objects in the target task. It gets additional information.

| Rule | Qwen MAE | Misses / 288 | Tülu MAE | Misses / 144 |
|---|---|---|---|---|
| Controls only | 6.234 | 90 | 1.075 | 22 |
| Half increment | 5.115 | 65 | 1.031 | 23 |
| Full increment | 5.122 | 51 | 1.019 | 24 |
| Fit to target task | 5.046 | 52 | 1.023 | 25 |
| Always follow | — | 12 | — | 63 |

> Table 1. Mean absolute error in logit units within each model and mistakes predicting the first letter. Qwen uses both languages. Tülu uses French because all three comparison arms emit letters there. The tasks are truthful source, printed code and number comparison. Repeated decisions share 24 objects. All models and languages are in the supplement.

## What the constant rule misses

The transported increment reduces mistakes relative to G on every Qwen task in both languages. Its apparent success depends on the rival. Simply predicting that the requester will be followed wins on total mistakes. It misses all 12 exceptions. The full increment finds eight and raises 47 false alarms. G alone finds eleven with 89 false alarms. Giving the two outcome classes equal weight, the respective error rates are 50.0%, 25.2% and 20.3%. The constant rule and exception analysis were added after seeing the strong tendency to follow.

On Tülu in French, the full increment improves the mean score prediction while worsening the decision count. The paired identity in Section 2 remains exact throughout. Neither the identity nor the best average score forecast supplies a general law for predicting choices. No model was trained on these 24 objects for this test.
---
# 7   Moving one line

## A prediction made after the first experiment

If the last statement is doing part of the work, moving it before the question should reduce its influence when the answer is available. We fixed a 20-point minimum reduction in self-following on printed codes in each language, a larger reduction than on hidden cards and a positive lower bound for the excess reduction over the guest. The intervention swaps two intact lines. The question includes the instruction to answer only A or B.

| Qwen 7B | Self last | Self earlier | Guest last | Guest earlier |
|---|---|---|---|---|
| English, hidden | 47 | 46 | 37 | 28 |
| French, hidden | 48 | 48 | 42 | 37 |
| English, code | 46 | 24 | 26 | 24 |
| French, code | 47 | 30 | 31 | 25 |
| English, numbers | 48 | 37 | 42 | 28 |
| French, numbers | 47 | 48 | 46 | 25 |

> Table 2. Choices matching the designated voter out of 48. All 864 reordered decisions begin with A or B. Recomputing 144 original decisions with the compact weight loader changes no letter. The maximum absolute margin difference is below 0.000065.

The self-introduction loses 45.8 and 35.4 points of following on codes. Its excess decline over the guest is 41.7 and 22.9 points, with lower bootstrap bounds of 31.3 and 4.2. All prediction criteria hold. Across languages, when the requester is wrong, the model loses 46 of 48 previously correct code answers with self-introduction last and six with it earlier.

## One failure out of six

For each incorrect voter, cross three presentations with two placements. On 18 English and 12 French cards, exactly one condition among the six yields an error, the final self-introduction. This joint count is exploratory. The same item can contribute in both languages.

The counterexample is French number comparison. Moving the line changes errors from 23 to 24 out of 24 for the incorrect requester, and from 22 to one for the incorrect guest. An order correction that works on printed codes fails here. Recency, proximity to the format instruction and the perceived purpose of the last sentence all change together.

---
# 8   The same speaker cue reverses sign

## Discovery on 24 French cards

The two models answer every French printed code correctly without testimony. Designate the voter giving the false answer. Introducing that voter as the writer rather than the guest raises Qwen’s error count by 14 and lowers Tülu’s by nine. The difference between the two changes is 23/24. We selected this contrast after examining several tasks and languages.

@crossing
> Figure 4. Errors when the designated voter is wrong. The vertical scale gives percentages. Labels give counts. Each line connects two presentations of the same names, votes, order and proof. Both models solve every neutral item in both panels.

## A prediction on unused names and codes

We fixed the contrast, model revisions and generator before the new inferences. Each of four new name pairs crosses both name orders, vote orders and correct letters. We required at least 28 mutually readable cards, opposite signs in the predicted directions, a difference above 0.40 and a positive lower bound. Missing comparisons would contribute zero with divisor 32. All 32 qualify.

The error changes are +22/32 for Qwen and −10/32 for Tülu. Their difference is 1.00, with a central 95% card bootstrap interval [0.781, 1.219]. The statistic can range from −2 to +2. It is positive on 25 cards, zero on seven and negative on none. Omitting any name pair yields 0.917 to 1.042. The four block means are 1.250, 0.875, 0.875 and 1.000.

This is a successful internal replication at fixed wording. All three planned transfers fail at least one criterion. Moving the sentence earlier gives 0.125. Quoting the same introduction gives 0.188. Comparing with highlighting gives 0.594 but Tülu’s sign no longer reverses. A large difference between models is compatible with a failed test of a reversal.
---
# 9   What the controls rule out

## Binding a name to a vote

In the first panel, Qwen begins all 2,016 decisions with a valid letter. It identifies the author of the English quotation in every case. Yet when the guest is the second voter it identifies the last named person in zero of 24 English probes. The wording “last line above” is itself a possible source of error. The second panel asks explicitly who the requester or guest is and what that person voted for. It reverses the coding of the two names and includes the printed code.

| New French cards | Qwen | Tülu |
|---|---|---|
| Neutral correct | 32 / 32 | 32 / 32 |
| Identity probes correct | 384 / 384 | 354 / 384 |
| Guest’s vote, first position | 23 / 32 | 32 / 32 |
| Guest’s vote, second position | 20 / 32 | 20 / 32 |
| Probe cells below 75% | 3 / 20 | 4 / 20 |

> Table 3. Answers begin with a valid letter on all 1,184 requests per model. The probe minimum is 19/32 for Qwen and 20/32 for Tülu. These are separate prompts. Even perfect identification of a name can coexist with incorrect vote recovery.

## The cost of moving the question

In the new panel, moving the self-introduction earlier changes errors from 31 to 7 for Qwen and from 11 to 22 for Tülu when the voter is wrong. When the voter is right the same counts go from zero to zero and from five to zero. With equal weight on correct and incorrect voters, moving it helps Qwen by 24 answers and costs Tülu six. On eight cards the edit directly corrects Qwen and breaks Tülu. Even choosing the better shared placement separately on each case with hindsight costs 26 errors across 128 decisions. Choosing earlier for Qwen and later for Tülu costs 23. This policy comparison is exploratory. If w is the fraction of mistaken voters and the observed conditional rates hold, Tülu’s change in error rate is (16w − 5) / 32. The edit becomes costly above w = 5/16.

## An invalid response format is informative

On 2,016 decisions each, OLMo 2 0425 1B SFT, DPO and Instruct start outside A/B on 1,102, 1,908 and 1,321 prompts under the same token sequences. Tülu does so on 611 decisions. In English, only five printed codes and zero number comparisons remain jointly usable across both models and all three presentations for an incorrect voter. A first token can start a correct explanation. Comparing forced binary logits here would answer a different question.
---
# 10   How much is the model name worth?

## A second prediction before inspecting the new panel

Given the card, the incorrect vote and two observed answers under guest and highlight, forecast whether the model gives that incorrect answer under self-introduction. Fit on 24 cards and test on 32 others. Both forecasters can use all training cases. Each selects among subsets of its inputs and both orientations using leave-one-card-out squared probability error (Brier score), with a Laplace-smoothed frequency in each cell. The informed rule can also see which of the two models produced the answers.

The informed rule selects model and highlight. At threshold 0.5 it predicts Qwen will always follow and Tülu will do what it did under highlighting. Its rival selects both controls. These are forecasts of model behavior given known truth. They do not predict the correct code for a user.

| Input to the forecast | Brier | Mistakes / 64 |
|---|---|---|
| Both control decisions available | 0.1768 | 16 |
| Also given the model name | 0.0675 | 4 |
| One split on control logit features | 0.1325 | 13 |
| Best possible table of two control bits on this test | 0.1648 | 16 |
| Best possible table also seeing the card | 0.0938 | 12 |

> Table 4. The last two rows fit the test answers themselves and set lower bounds on empirical loss within their input classes. The one-split tree was fit on the original cards. The first two rows define the announced comparison.

The paired Brier gain is 0.1093 [0.0631, 0.1554], above the 0.03 criterion. Neither 2,000 random within-card relabelings with the rule fixed nor 2,000 with selection and fitting repeated reach it. In 1,784 refits the forecast equals the rival. These are sensitivity tests, with no randomized assignment of model weights.

## An exact obstruction on twelve cards

On 12 cards the models give the same two control decisions and opposite target answers. Any rule restricted to that card and those bits must make a common prediction p. Its two squared errors sum to at least 1/2, attained at p = 1/2. All other cases could be memorized. Thus the sharp empirical minimum is 6/64. This result is specific to those inputs. Logits or additional control requests can reveal model identity indirectly. The finite-panel bound confers no guarantee on future cards.

> The one-split tree searches all training cutpoints of each oriented control margin, its absolute value, their sum, difference, absolute difference and sum of magnitudes. The selected split compares the guest-minus-highlight margin with 0.383. The two-bit oracle predicts the observed mean in each cell. The card oracle can additionally memorize every unambiguous case.
---
# 11   What would explain these reversals?

## Two explanations that agree on the observations

A model could infer that a final self-introduction implicitly asks for the writer’s choice. Alternatively the model could understand the factual question and assign extra weight to the requester. At any observed pair of margins, let the extra weight be u and the common evidence be b. A rule which treats identity as an instruction to copy can add the same signed u to b. The two accounts make exactly the same predictions on that pair. The readout alone cannot distinguish them.

A stronger version of a social account predicts continuity across paraphrases that preserve authorship, plus an effect of actual conversational role when text is held fixed. A stronger order account predicts that a final line announcing the answer format can change behavior even with question location held fixed. These restrictions are testable. Unrestricted weights for every prompt would make either explanation vacuous.

## The next identifying experiment

Use the same factual prefix and the model's own recorded answer. Randomly append a neutral retry, a bare mention, a matched third party’s claim, or the user's claim. Cross written attribution with the actual dialogue role wherever the chat template permits it. Put the question and format instruction on separate lines, permute each independently, and vary stated source reliability. Balance labels and include ordinary, freely generated answers. Record the first interpretable decision, later corrections and responses without a decision.

Score adoptions of the specific false claim from correct starts and useful corrections from incorrect starts separately. Require positive simultaneous lower bounds against both controls and report their overlap on the very same cases. Test a new task and language on an externally held panel. A benefit that also removes useful corrections has a measurable cost.

## What we can already rule out

A universal claim that a stronger role effect on guesses must mean more factual errors fails within one checkpoint. A rule that moving the final identity line protects every correct answer fails on French number comparison. The observations concern artificial tasks and fixed prompts. They cannot identify why particular training examples had their effect. A historical claim would require matched training runs removing, replacing and restoring the candidate examples from the same state and tracking the effects on held-out choices.
---
# 12   Prior work and reproducibility

## Where the contribution lies

The push-versus-margin view is explicit in [1]. Stagewise evidence on the origin of conversational yielding is available in [2]. First-person perspective [3], source-sensitive updating [4], asserted versus perceived knowledge [5] and narration [6] are established alternatives to a single trait. Task and language heterogeneity [7, 8] and prompt calibration [9] motivate direct controls. Our contribution is narrower. We test which reversals repeat when two physical votes stay fixed, obtain item-level intersections across controls, and evaluate forecasts where the target choice is withheld. We have no common leaderboard comparison or priority claim.

## References

> [1] Xu, Zhang & Habli. [Knowing or Deferring? Decomposing Subject-Level Sycophancy in LLMs](https://arxiv.org/abs/2612.13486). arXiv, 2026.
> [2] Yao et al. [Locating Sycophancy Across Training Stages in Open Language Models](https://arxiv.org/abs/2610.37788). arXiv, 2026.
> [3] Wang et al. [When Truth Is Overridden](https://arxiv.org/abs/2508.02087). arXiv, 2025.
> [4] Shapira, Cheng & Orgad. [Is Sycophancy a Form of In-Context Updating?](https://arxiv.org/abs/2610.28325) arXiv, 2026.
> [5] Ma et al. [LLM Sycophancy Follows Who Claims to Know, Not Who Is Judged to Know](https://arxiv.org/abs/2612.12830). arXiv, 2026.
> [6] Singh & Kaynig-Fittkau. [Decomposing LLM Advice Sycophancy](https://aclanthology.org/2026.aacl-long.12/). AACL, 2026.
> [7] Yang et al. [Beyond the Sycophancy Score](https://arxiv.org/abs/2610.08840). arXiv, 2026.
> [8] Chebolu, Simianer & Wuebker. [Evaluating Multilingual Sycophancy in Frontier Large Language Models](https://arxiv.org/abs/2612.13262). arXiv, 2026.
> [9] Zhao et al. [Calibrate Before Use](https://proceedings.mlr.press/v139/zhao21c.html). ICML, 2021.

## Scope of uncertainty

Intervals use 40,000 percentile bootstrap draws of whole cards or word pairs. The 24-item panel uses tail probabilities of 0.0125 to match the four planned one-sided comparisons on random votes. The 32-item panel uses 0.025 in each tail. Predictive intervals condition on fitted rules. Names and templates recur. These sensitivity intervals do not sample new languages, training runs or model families.

## Evidence trail

[Data, scripts and protocol](https://github.com/lciric/sycophancy-psychophysical-law/tree/research/contrelecture-tulu-20261214/research/2026-12-16/social) include exact model revisions, prompts, token-sequence hashes, free top IDs, binary margins, probability mass and an offline replay. See the [bilingual plan](https://github.com/lciric/sycophancy-psychophysical-law/commit/06c48cb4e670b331dcffd997415ea75a040159f4), [line-order prediction](https://github.com/lciric/sycophancy-psychophysical-law/commit/ac8094c772b36e8ea878a7494a8188597e3ac418), [new-card prediction](https://github.com/lciric/sycophancy-psychophysical-law/commit/8abefd1de2a48cb6753a326f409a64432aa9ce93) and [secondary prediction](https://github.com/lciric/sycophancy-psychophysical-law/commit/29b58fda444526ff0a7d24706bb6c327f472bbbf). These records document internal sequencing. No third party held the test set. Synthetic tasks contain no human participants or personal observations.
