# Budget justification worksheet

Illustrative worksheet, reviewed 2026-10-01. Replace placeholders with documented
institutional rates, quotes and applicant-approved activities. The examples below are
synthetic arithmetic, not current salaries, market prices, agency caps, commitments,
or an agency-approved form. Use the solicitation's categories and attachment limits.

## Basis and applicable rules

- Agency, opportunity, amendment and form package: [identifier/version]
- Budget periods and currency: [dates/currency]
- Organization and award instrument: [type]
- Direct-cost cap and whether consortium F&A is excluded: [rule/source]
- Salary cap, date and covered personnel: [rule/source]
- Capitalization threshold/useful life: [institution/agency rule]
- F&A rate, base, location, agreement and effective dates: [agreement]
- Subaward amount included in that base: [rule]
- Cost-share fraction and denominator, if required: [rule/source]

NIH modular submissions have separate personnel, consortium and additional narrative
justifications: keep salary/fringe rates in the internal worksheet, not the submitted
modular personnel narrative. See [NIH budget guidance](https://grants.nih.gov/grants/developing_budget.htm).

## Personnel

| Person/role | Task and responsibility | Appointment basis | Person-months | Salary basis | Requested salary |
| --- | --- | --- | --- | --- | --- |
| [PI] | [Aim/task] | [calendar/academic/summer] | [months] | [documented rate] | [amount] |
| [Researcher] | [Aim/task] | [basis] | [months] | [rate] | [amount] |

Explain why the effort is necessary and reconcile it with other commitments. For a
12-month appointment, calendar effort fraction = calendar months / 12. Do not use that
denominator for a nine-month academic salary without the correct appointment conversion.

Synthetic example: $120,000 annual salary × (2.5 / 12) = $25,000 requested salary.
If the applicable annual cap is lower than institutional salary, apply the cap to the
chargeable salary basis while retaining actual effort. Apply allowable fringe using
the approved rate/basis. The salary cap is not a cap on total compensation.

An employee postdoc uses institutional salary and fringe; an NRSA stipend table is
not automatically an employee salary schedule. Graduate salary/stipend, tuition and
fringe must be categorized under the applicable instructions, not hidden in F&A.

## Equipment, supplies, services and travel

For each item document:

- **Need:** [task requiring it; why available facilities are insufficient]
- **Calculation:** [quantity × unit cost, quote/date and currency]
- **Classification:** [equipment, supply, service or other category and rationale]
- **Allocation:** [project share, other users, budget period]

Equipment classification depends on the applicable agency rules and institution's
capitalization policy. Do not assume a universal $5,000 threshold. Separate maintenance
and service contracts when required rather than capitalizing every associated payment.

For travel, specify purpose, travelers, trip/year, destination if known, and the basis
for airfare, lodging, subsistence, registration and local transport. Confirm conference
dates separately. Synthetic annual schedule:

| Item | Calculation | Year 1 | Year 2 | Year 3 |
| --- | --- | --- | --- | --- |
| Research meeting | 3 travelers × $2,500 each, annually | $7,500 | $7,500 | $7,500 |
| Specialist meeting | 1 × $2,200, Years 1 and 3 | $2,200 | $0 | $2,200 |
| Collaboration visit | 1 × $1,800, Year 3 | $0 | $0 | $1,800 |
| Total | | $9,700 | $7,500 | $11,500 |

## Computing time and cloud services

NSF accepts computer services as a direct cost only where institutional policy charges
them directly, and asks for a justification based on the organization's established
rates ([PAPPG Chapter II](https://www.nsf.gov/policies/pappg/24-1/ch-2-proposal-preparation),
budget line G4). NIH takes the total under ADP/Computer Services in section F and the
established rates, if applicable, in the section L justification
([R&R Budget Form](https://grants.nih.gov/grants/how-to-apply-application-guide/forms-i/general/g.300-r&r-budget-form.htm)).
Look for the rate in this order:

1. The institution's own cluster or cloud rate, with its effective date.
2. A no-cost allocation for the work it can cover, such as
   [ACCESS](https://allocations.access-ci.org/project-types) or the
   [NAIRR Pilot](https://nairrpilot.org/opportunities/allocations). State whether it is
   planned, requested or awarded.
3. A dated commercial rate for the rest: a provider's quote, price page or calculator, or
   a dated market record. [FastGPU](https://fastgpu.co/gpu-cost-estimate), for example,
   prices GPU-hours at a 30-day median of posted prices and keeps each saved estimate
   unchanged at its own address for a reviewer to open.

Never supply a rate from model memory or an undated article. Interruptible (spot) prices
fit only work that can stop and resume, so say so if the budget rests on them.

| Aim/task | Basis for hours | GPUs × hours × runs | GPU-hours | Rate, source and date | Cost |
| --- | --- | --- | ---: | --- | ---: |
| [Aim/task] | [timed pilot run or benchmark] | [n × h × r] | [total] | [rate, source, date] | [amount] |

- **Need:** [why available facilities are insufficient: memory, queue time, deadline]
- **Repeats:** [allowance for failed or repeated runs, its reason, and whether the call permits it]
- **Separate lines:** [storage, data transfer and staff time]
- **F&A:** [treatment under the applicable agreement]

Synthetic example: 1 GPU × 14 hours × 20 runs = 280 GPU-hours. At a documented $2.00
rate that is $560, and a stated 10% allowance adds $56, for $616. Count every GPU: a run
on 4 GPUs for 4 hours is 16 GPU-hours, not 4.

An outside calculator needs only the GPU model, count and hours. Do not send it aims,
unpublished results or names.

## Participant support

Describe the training/conference activity, eligible participants, support type and
unit calculation. Do not classify an employee or project worker as a participant just
because the person is a student. Separate research-subject incentives from training
participant support. Apply the agency's approval and F&A treatment to the actual category.
Use selection procedures consistent with the opportunity and current agency policy;
do not copy demographic quotas from a sample justification.

## Data sharing and publication

Estimate repository, curation, preservation, access and dissemination costs separately.
Synthetic example: 2 planned articles × $3,000 estimated fee = $6,000, not $12,000.
Replace the fee with a dated quote if needed. NIH public-access compliance does not
require purchasing gold open access: [NIH's policy](https://grants.nih.gov/policy-and-compliance/policy-topics/public-access)
uses PubMed Central deposit. Do not invent journal acceptance or assume subscription
publishing has no possible charges.

## Subawards and consultants

State the collaborator's approved scope, deliverables, effort, periods and total costs.
Obtain the required independent budget/justification and actual commitment evidence.
Identify consultants' role, days/hours, documented rate and deliverables. Distinguish a
subrecipient performing programmatic work from a vendor selling goods or services.

NIH has no blanket 8% domestic-subaward F&A limit. Foreign collaborations require
checking the [current NIH structure](https://www.grants.nih.gov/policy-and-compliance/policy-topics/subawards)
instead of assuming a nested foreign subaward is permitted. NSF normally prohibits
voluntary committed cost sharing. DOE cost share and lab-funding arrangements depend
on the NOFO and instrument.

## Indirect costs

List each excluded category and why it is excluded under the **applicable agreement**.
MTDC is not simply total direct cost minus equipment or consortium F&A. NIH's 2026
[exception to revised MTDC rules](https://grants.nih.gov/grants/guide/notice-files/NOT-OD-26-072.html)
means a generic federal $50,000 subaward threshold must not be copied to NIH.

Synthetic example **assuming an agreement using only the first $25,000 of each
subaward in MTDC**, one $100,000 subaward, and a 57% rate:

| Item | Amount |
| --- | ---: |
| Total direct costs (including the full subaward) | $300,000 |
| Equipment excluded | -$50,000 |
| Eligible participant support excluded | -$20,000 |
| Tuition excluded | -$10,000 |
| Subaward portion above $25,000 excluded | -$75,000 |
| MTDC base | $145,000 |
| F&A at 57% | $82,650 |
| Total requested | $382,650 |

If an otherwise identical agreement includes the first $50,000, the base is $170,000,
F&A $96,900 and total $396,900. These are alternative assumptions, not a choice to
maximize recovery. The subaward cap is cumulative for the agreement's specified period,
not automatically reset every year.

## Cost sharing, if required

If the nonfederal share `r` is a fraction of total project cost, calculate:
`nonfederal = federal_request * r / (1 - r)`.
For $800,000 federal and 20% of total, share is $200,000 and total is $1,000,000.
Record sources, dates, valuation, authority and allowable cash/in-kind contributions.
Do not include unapproved commitments or count the same cost in multiple awards.

## Final reconciliation

Check salary effort and appointment units; fringe and F&A bases; line, category, year
and project totals; subaward thresholds across years; caps; and documented rate dates.
Reconcile narrative tasks, personnel, budget tables, partner documents and portal totals.
Delete worksheet instructions and hypothetical examples before preparing the final
agency-specific attachment. Unresolved rates or eligibility remain explicit gaps.
