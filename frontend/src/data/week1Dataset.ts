export type SenseLabel =
  | 'financial_institution'
  | 'river_edge'
  | 'flying_mammal'
  | 'sports_equipment'
  | 'bird'
  | 'construction_machine'

export type TestSentence = {
  id: string
  targetWord: 'bank' | 'bat' | 'crane'
  sentence: string
  sense: SenseLabel
  senseLabel: string
  notes: string
  included: boolean
  dataset: 'main' | 'pilot' | 'challenge'
  version: string
}

const VERSION = 'week1-main-v1'

function row(
  id: string,
  targetWord: TestSentence['targetWord'],
  sentence: string,
  sense: SenseLabel,
  senseLabel: string,
): TestSentence {
  return {
    id,
    targetWord,
    sentence,
    sense,
    senseLabel,
    notes: '',
    included: true,
    dataset: 'main',
    version: VERSION,
  }
}

/** 3 words × 2 senses × 8 sentences = 48. Exactly one target occurrence each. */
export const WEEK1_MAIN_SENTENCES: TestSentence[] = [
  // bank — financial
  row('bank-fin-01', 'bank', 'After the audit, the bank revised its lending criteria for small farms.', 'financial_institution', 'Financial institution'),
  row('bank-fin-02', 'bank', 'She deposited the grant check at the bank before noon.', 'financial_institution', 'Financial institution'),
  row('bank-fin-03', 'bank', 'Interest rates at the bank remained unusually stable that quarter.', 'financial_institution', 'Financial institution'),
  row('bank-fin-04', 'bank', 'The teller at the bank asked for two forms of identification.', 'financial_institution', 'Financial institution'),
  row('bank-fin-05', 'bank', 'Investors worried when the bank announced unexpected write-downs.', 'financial_institution', 'Financial institution'),
  row('bank-fin-06', 'bank', 'He refinanced through a bank that specialized in cooperative housing.', 'financial_institution', 'Financial institution'),
  row('bank-fin-07', 'bank', 'Fraud alerts from the bank interrupted dinner three nights in a row.', 'financial_institution', 'Financial institution'),
  row('bank-fin-08', 'bank', 'Regulators required the bank to hold additional capital reserves.', 'financial_institution', 'Financial institution'),
  // bank — river
  row('bank-riv-01', 'bank', 'Willows leaned over the muddy bank after the spring thaw.', 'river_edge', 'River edge'),
  row('bank-riv-02', 'bank', 'They picnicked on the grassy bank opposite the old mill.', 'river_edge', 'River edge'),
  row('bank-riv-03', 'bank', 'Erosion had undercut the bank where the current turned sharply.', 'river_edge', 'River edge'),
  row('bank-riv-04', 'bank', 'Footprints of deer lined the soft bank at dawn.', 'river_edge', 'River edge'),
  row('bank-riv-05', 'bank', 'Children skipped stones from the gravel bank into the shallows.', 'river_edge', 'River edge'),
  row('bank-riv-06', 'bank', 'Fog clung to the far bank until late morning.', 'river_edge', 'River edge'),
  row('bank-riv-07', 'bank', 'The canoe scraped the rocky bank as they pulled ashore.', 'river_edge', 'River edge'),
  row('bank-riv-08', 'bank', 'Wildflowers crowded the upper bank above the high-water mark.', 'river_edge', 'River edge'),
  // bat — mammal
  row('bat-mam-01', 'bat', 'A bat darted under the bridge, chasing insects in the dusk.', 'flying_mammal', 'Flying mammal'),
  row('bat-mam-02', 'bat', 'Researchers tagged each bat before releasing it into the cave.', 'flying_mammal', 'Flying mammal'),
  row('bat-mam-03', 'bat', 'The injured bat clung to the attic beam for hours.', 'flying_mammal', 'Flying mammal'),
  row('bat-mam-04', 'bat', 'Echoes helped the bat navigate the dense forest canopy.', 'flying_mammal', 'Flying mammal'),
  row('bat-mam-05', 'bat', 'Villagers saw a bat emerge from the abandoned silo at twilight.', 'flying_mammal', 'Flying mammal'),
  row('bat-mam-06', 'bat', 'Guano beneath the roost showed that the bat colony had grown.', 'flying_mammal', 'Flying mammal'),
  row('bat-mam-07', 'bat', 'Infrared cameras captured a bat drinking from the pond.', 'flying_mammal', 'Flying mammal'),
  row('bat-mam-08', 'bat', 'One bat carried a radio transmitter no heavier than a coin.', 'flying_mammal', 'Flying mammal'),
  // bat — sports
  row('bat-spo-01', 'bat', 'He tightened his grip on the bat before the final pitch.', 'sports_equipment', 'Sports equipment'),
  row('bat-spo-02', 'bat', 'The cracked bat was replaced between innings without comment.', 'sports_equipment', 'Sports equipment'),
  row('bat-spo-03', 'bat', 'She chose a lighter bat to improve her swing speed.', 'sports_equipment', 'Sports equipment'),
  row('bat-spo-04', 'bat', 'Pine tar darkened the handle of the bat after months of use.', 'sports_equipment', 'Sports equipment'),
  row('bat-spo-05', 'bat', 'The umpire inspected the bat for illegal modifications.', 'sports_equipment', 'Sports equipment'),
  row('bat-spo-06', 'bat', 'Kids signed the commemorative bat after the charity game.', 'sports_equipment', 'Sports equipment'),
  row('bat-spo-07', 'bat', 'Aluminum hummed when the bat met the ball squarely.', 'sports_equipment', 'Sports equipment'),
  row('bat-spo-08', 'bat', 'Coaches measured the bat against league length limits.', 'sports_equipment', 'Sports equipment'),
  // crane — bird
  row('crane-bir-01', 'crane', 'A crane waded through the marsh, pausing between careful steps.', 'bird', 'Bird'),
  row('crane-bir-02', 'crane', 'Migrating flocks included one crane that lagged behind the others.', 'bird', 'Bird'),
  row('crane-bir-03', 'crane', 'The nesting crane defended a shallow scrape in the reeds.', 'bird', 'Bird'),
  row('crane-bir-04', 'crane', 'Photographers waited for the crane to unfold its wings.', 'bird', 'Bird'),
  row('crane-bir-05', 'crane', 'Calls of the crane carried across the flooded plain at sunrise.', 'bird', 'Bird'),
  row('crane-bir-06', 'crane', 'Banding records showed the crane had nested here before.', 'bird', 'Bird'),
  row('crane-bir-07', 'crane', 'Students sketched the crane while it probed the mud for food.', 'bird', 'Bird'),
  row('crane-bir-08', 'crane', 'Conservationists tracked every crane that used the reserve.', 'bird', 'Bird'),
  // crane — machine
  row('crane-mac-01', 'crane', 'The tower crane lifted steel beams over the unfinished plaza.', 'construction_machine', 'Construction machine'),
  row('crane-mac-02', 'crane', 'Operators parked the mobile crane beside the excavated trench.', 'construction_machine', 'Construction machine'),
  row('crane-mac-03', 'crane', 'Safety officers halted the crane when wind speeds rose.', 'construction_machine', 'Construction machine'),
  row('crane-mac-04', 'crane', 'A rented crane placed the HVAC unit on the roof overnight.', 'construction_machine', 'Construction machine'),
  row('crane-mac-05', 'crane', 'Blueprints marked where the crane would stage during phase two.', 'construction_machine', 'Construction machine'),
  row('crane-mac-06', 'crane', 'The harbor crane unloaded containers under sodium lights.', 'construction_machine', 'Construction machine'),
  row('crane-mac-07', 'crane', 'Mechanics replaced a worn cable on the aging crane.', 'construction_machine', 'Construction machine'),
  row('crane-mac-08', 'crane', 'Neighbors complained about the crane blocking morning traffic.', 'construction_machine', 'Construction machine'),
]

export const WEEK1_CHALLENGE_SENTENCES: TestSentence[] = [
  {
    id: 'chal-bank-01',
    targetWord: 'bank',
    sentence: 'They met by the bank.',
    sense: 'financial_institution',
    senseLabel: 'Underspecified (do not force ground truth)',
    notes: 'Genuinely underspecified; keep separate from primary metrics.',
    included: true,
    dataset: 'challenge',
    version: 'week1-challenge-v1',
  },
  {
    id: 'chal-bat-01',
    targetWord: 'bat',
    sentence: 'The bat was surprising.',
    sense: 'flying_mammal',
    senseLabel: 'Underspecified (do not force ground truth)',
    notes: 'Ambiguous without further context.',
    included: true,
    dataset: 'challenge',
    version: 'week1-challenge-v1',
  },
]

export function countTargetOccurrences(sentence: string, target: string): number {
  const re = new RegExp(`\\b${target}\\b`, 'gi')
  return (sentence.match(re) ?? []).length
}

export function validateMainDataset(rows: TestSentence[]): string[] {
  const errors: string[] = []
  const main = rows.filter((r) => r.dataset === 'main' && r.included)
  if (main.length !== 48) {
    errors.push(`Expected 48 included main sentences, found ${main.length}.`)
  }
  for (const row of main) {
    const n = countTargetOccurrences(row.sentence, row.targetWord)
    if (n !== 1) {
      errors.push(`${row.id}: expected one "${row.targetWord}", found ${n}.`)
    }
  }
  return errors
}
