// Each row is a chronological trio of stable timeline IDs.
const sequences = {
  'human-needs': [
    ['neolithic-farming', 't1-jericho-s-stone-wall', 't1-banpo-village-flourishes'],
    ['t1-houses-at-atalh-y-k', 'sumer-cities', 'egypt-unify'],
    ['t1-farming-at-mehrgarh', 't1-early-harappan-towns', 'indus-mature'],
    ['sumer-cities', 't1-sargon-builds-an-empire', 'hammurabi'],
    ['egypt-unify', 't1-djoser-s-step-pyramid', 't1-expedition-to-punt'],
    ['indus-mature', 't1-indus-urban-decline', 'shang-oracle'],
    ['t1-early-accounts-at-uruk', 't1-laws-of-ur-nammu', 't1-nineveh-s-royal-library'],
    ['t1-rice-at-jiahu', 't1-banpo-village-flourishes', 'shang-oracle'],
    ['khufu', 't1-reunification-from-thebes', 't1-battle-of-kadesh'],
    ['t1-jericho-s-stone-wall', 't1-indus-seals-reach-mesopotamia', 't1-indus-urban-decline'],
  ],
  'european-civilisation': [
    ['olympics', 'cleisthenes', 't2-marathon'],
    ['t2-marathon', 't2-salamis', 't2-delian-league'],
    ['t2-delian-league', 'peloponnesian', 't2-athens-surrenders'],
    ['roman-republic', 'twelve-tables', 'augustus'],
    ['t2-first-punic-war', 't2-hannibal-crosses-the-alps', 't2-zama'],
    ['t2-destruction-of-carthage', 'julian-calendar', 'augustus'],
    ['t2-hadrian-visits-britain', 't2-citizenship-extended', 'milan'],
    ['t2-constantinople-dedicated', 'west-rome-falls', 'justinian'],
    ['t2-monte-cassino', 'charlemagne', 't2-division-at-verdun'],
    ['t2-canossa', 't2-concordat-of-worms', 'gothic-rise'],
  ],
  'islamic-civilisation-eurasia': [
    ['alexander', 'han-silk', 'muhammad-born'],
    ['muhammad-born', 't3-first-revelations', 'hijra'],
    ['hijra', 't3-badr', 't3-entry-into-mecca'],
    ['t3-hudaybiyyah', 'muhammad-dies', 't3-yarmouk'],
    ['t3-fustat-founded', 'umayyad', 't3-crossing-gibraltar'],
    ['abbasid', 't3-c-rdoba-emirate', 'baghdad'],
    ['baghdad', 'khwarizmi', 't3-book-of-optics'],
    ['t3-medical-translation', 't3-al-azhar-founded', 't3-geography-for-roger-ii'],
    ['first-crusade', 'jerusalem-1099', 'saladin'],
    ['t3-ibn-battuta-sets-out', 't3-journey-to-india-s-coast', 't3-travel-account-compiled'],
  ],
  'early-hong-kong': [
    ['t4-qin-expansion-south', 't4-nanyue-established', 't4-han-annexation'],
    ['t4-han-annexation', 't4-dongguan-commandery', 'song-founded'],
    ['t4-dongguan-commandery', 'tang-kam-tin', 't4-xin-an-county-established'],
    ['t4-lin-an-falls', 't4-change-of-emperor', 't4-battle-of-yamen'],
    ['song-founded', 't4-flight-along-the-coast', 'yuan'],
    ['t4-xin-an-county-established', 't4-coastal-evacuation-ordered', 't4-return-permitted'],
    ['t4-coastal-evacuation-ordered', 't4-maritime-restrictions-eased', 'tai-hang-1880'],
    ['tai-hang-1880', 't4-lei-cheng-uk-excavation', 't4-ping-shan-heritage-trail-opens'],
    ['t4-lei-cheng-uk-excavation', 't4-tomb-opens-to-visitors', 't4-tang-clan-gallery-opens'],
    ['t4-ping-shan-heritage-trail-opens', 't4-tang-clan-gallery-opens', 'ich-2011'],
  ],
  'rise-of-modern-europe': [
    ['t5-florence-baptistery-competition', 'florence-dome', 't5-printing-in-venice'],
    ['t5-gutenberg-bible', 't5-printing-in-venice', 't5-portable-classics'],
    ['luther-1517', 't5-diet-of-worms', 't5-act-of-supremacy'],
    ['t5-diet-of-worms', 't5-council-of-trent-opens', 't5-peace-of-augsburg'],
    ['t5-copernicus-publishes', 't5-kepler-s-new-astronomy', 't5-principia-published'],
    ['t5-starry-messenger', 't5-principia-published', 't5-newcomen-engine'],
    ['t5-newcomen-engine', 't5-watt-s-patent', 'iron-bridge-1781'],
    ['bastille-1789', 't5-flight-to-varennes', 't5-republic-proclaimed'],
    ['t5-republic-proclaimed', 'louis-xvi-1793', 'napoleon-emperor-1804'],
    ['t5-watt-s-patent', 't5-liverpool-manchester-railway', 't5-factory-act'],
  ],
  'european-colonial-expansion': [
    ['t6-ceuta-taken', 't6-dias-rounds-the-cape', 'da-gama-1498'],
    ['t6-dias-rounds-the-cape', 'columbus-1492', 't6-treaty-of-tordesillas'],
    ['t6-treaty-of-tordesillas', 'da-gama-1498', 't6-goa-seized'],
    ['da-gama-1498', 't6-portuguese-viceroy', 't6-capture-of-malacca'],
    ['t6-capture-of-malacca', 't6-cort-s-lands', 't6-tenochtitlan-falls'],
    ['t6-cort-s-lands', 't6-tenochtitlan-falls', 't6-spanish-forces-enter-cuzco'],
    ['t6-portuguese-settlement-in-macao', 't6-portuguese-exclusion-from-japan', 't6-dutch-move-to-dejima'],
    ['t6-spanish-forces-enter-cuzco', 't6-luanda-founded', 't6-revolt-in-saint-domingue'],
    ['t6-luanda-founded', 't6-haiti-declares-independence', 't6-brazil-abolishes-slavery'],
    ['t6-revolt-in-saint-domingue', 't6-haiti-declares-independence', 't6-brazil-abolishes-slavery'],
  ],
  'united-states': [
    ['t7-stamp-act', 't7-tea-destroyed-in-boston', 't7-first-continental-congress'],
    ['t7-first-continental-congress', 't7-lexington-and-concord', 'us-independence-1776'],
    ['t7-saratoga', 't7-french-alliance', 't7-yorktown-surrender'],
    ['t7-yorktown-surrender', 't7-treaty-of-paris', 'us-constitution-1787'],
    ['louisiana-1803', 't7-lewis-and-clark-depart', 'monroe-1823'],
    ['monroe-1823', 't7-indian-removal-act', 't7-cherokee-removal'],
    ['t7-treaty-of-guadalupe-hidalgo', 't7-gold-rush-migration', 'civil-war-1861'],
    ['civil-war-1861', 'emancipation-1863', 't7-railroad-strike'],
    ['t7-railroad-strike', 'railroad-1869', 'chinese-exclusion-1882'],
    ['chinese-exclusion-1882', 't7-yick-wo-decision', 't7-wong-kim-ark-decision'],
  ],
  'hong-kong-late-19th': [
    ['t8-canton-system-consolidated', 't8-east-india-company-monopoly-ends-in-china', 't8-destruction-of-opium-at-humen'],
    ['t8-destruction-of-opium-at-humen', 't8-british-occupation-of-hong-kong-island', 'treaty-nanking-1842'],
    ['treaty-nanking-1842', 'convention-peking-1860', 'new-territories-1898'],
    ['t8-morrison-education-society-school-moves-to-hong-kong', 't8-central-school-opens', 't8-belilios-public-school-takes-its-name'],
    ['t8-man-mo-temple-takes-shape', 't8-tung-wah-hospital-incorporated', 'tung-wah-1872'],
    ['convention-peking-1860', 't8-hongkong-and-whampoa-dock-company-established', 't8-hsbc-opens-for-business'],
    ['t8-hsbc-opens-for-business', 'tung-wah-1872', 'po-leung-kuk-1878'],
    ['po-leung-kuk-1878', 't8-college-of-medicine-for-chinese-opens', 't8-plague-reaches-hong-kong'],
    ['t8-hongkong-and-whampoa-dock-company-established', 't8-kowloon-ferry-company-begins-service', 't8-star-ferry-company-formed'],
    ['tung-wah-1872', 't8-plague-reaches-hong-kong', 't8-public-health-and-buildings-ordinance'],
  ],
  'two-world-wars': [
    ['t9-german-unification-changes-the-balance', 'triple-alliance-1882', 'triple-entente-1907'],
    ['triple-entente-1907', 't9-annexation-of-bosnia-and-herzegovina', 'sarajevo-1914'],
    ['t9-the-marne-and-the-end-of-a-short-war-plan', 'tanks-somme-1916', 't9-armistice-on-11-november'],
    ['t9-armistice-on-11-november', 'versailles-1919', 't9-reparations-bill-fixed'],
    ['t9-occupation-of-the-ruhr', 't9-locarno-agreements', 'depression-1929'],
    ['manchuria-1931', 't9-war-spreads-from-the-marco-polo-bridge', 'pearl-harbor-1941'],
    ['hitler-1933', 'nuremberg-laws-1935', 't9-november-pogroms'],
    ['wwii-1939', 't9-fall-of-france-and-battle-of-britain', 't9-normandy-landings'],
    ['t9-wannsee-conference', 't9-nuremberg-judgments', 'genocide-convention-1951'],
    ['india-1947', 'bandung-1955', 't9-belgrade-summit'],
  ],
  'cold-war': [
    ['t10-four-powers-occupy-germany', 't10-bizonia-takes-shape', 't10-two-german-states-emerge'],
    ['iron-curtain-1946', 'marshall-1947', 'nato-1949'],
    ['t10-korea-divided-for-surrender', 't10-rival-korean-governments-form', 't10-inchon-landing-reverses-the-advance'],
    ['t10-inchon-landing-reverses-the-advance', 't10-armistice-at-panmunjom', 'warsaw-1955'],
    ['nato-1949', 'warsaw-1955', 'berlin-wall-1961'],
    ['t10-batista-flees-cuba', 't10-bay-of-pigs-invasion-fails', 'cuban-1962'],
    ['t10-bay-of-pigs-invasion-fails', 't10-naval-quarantine-announced', 't10-direct-communications-link-agreed'],
    ['t10-french-defeat-at-i-n-bi-n-ph', 't10-tet-offensive', 't10-fall-of-saigon'],
    ['t10-soviet-forces-suppress-the-hungarian-revolt', 't10-prague-spring-crushed', 't10-gda-sk-agreements'],
    ['t10-gda-sk-agreements', 'wall-open-1989', 'ussr-1991'],
  ],
  'international-cooperation': [
    ['t11-league-of-nations-convenes', 't11-league-imposes-sanctions-on-italy', 'un-1945'],
    ['t11-dumbarton-oaks-talks', 't11-charter-signed-in-san-francisco', 't11-un-sends-truce-observers'],
    ['t11-un-sends-truce-observers', 'geneva-conventions-1949', 't11-emergency-force-deployed-in-egypt'],
    ['t11-schuman-declaration', 't11-treaty-of-paris-on-coal-and-steel', 't11-treaties-of-rome'],
    ['t11-treaty-of-paris-on-coal-and-steel', 't11-treaties-of-rome', 't11-maastricht-treaty-signed'],
    ['t11-emergency-force-deployed-in-egypt', 't11-cyprus-mission-begins', 't11-genocide-in-rwanda'],
    ['t11-indonesia-and-malaysia-end-confrontation', 'asean-1967', 't11-first-asean-summit'],
    ['asean-1967', 't11-vietnam-joins-asean', 't11-cambodia-joins-asean'],
    ['t11-first-asean-summit', 't11-maastricht-treaty-signed', 't11-vietnam-joins-asean'],
    ['t11-cyprus-mission-begins', 't11-first-asean-summit', 't11-cambodia-joins-asean'],
  ],
  'hong-kong-20th-century': [
    ['t12-seamen-s-strike', 't12-canton-hong-kong-strike-begins', 't12-strike-and-boycott-end'],
    ['heung-yee-kuk-1926', 't12-refugees-arrive-as-war-spreads', 'hk-attack-1941'],
    ['t12-refugees-arrive-as-war-spreads', 't12-christmas-day-surrender', 't12-stanley-civilian-camp-opens'],
    ['t12-stanley-civilian-camp-opens', 'shek-kip-mei-1953', 't12-early-multi-storey-resettlement-blocks'],
    ['t12-early-multi-storey-resettlement-blocks', 't12-severe-water-restrictions', 't12-plover-cove-reservoir-completed'],
    ['t12-rediffusion-launches-television', 'tvb-1967', 't12-the-theme-song-of-the-fatal-irony-becomes-a-hit'],
    ['tvb-1967', 'icac-1974', 'joint-declaration-1984'],
    ['t12-plover-cove-reservoir-completed', 't12-tsuen-wan-line-opens', 't12-tuen-mun-town-hall-opens'],
    ['t12-the-theme-song-of-the-fatal-irony-becomes-a-hit', 't12-hong-kong-coliseum-opens', 't12-tuen-mun-town-hall-opens'],
    ['t12-tsuen-wan-line-opens', 'joint-declaration-1984', 'handover-1997'],
  ],
};

// Permutations refer to indices in the ordered trio. The quiz shows one-based
// positions in the displayed list, so the options work in all three languages.
const permutations = [[0,1,2], [0,2,1], [1,0,2], [1,2,0], [2,0,1], [2,1,0]];

export function orderQuestions(topicId, grade, events, rank) {
  const byId = new Map(events.filter(e => e.topicId === topicId).map(e => [e.id, e]));
  return sequences[topicId].map(ids => {
    const id = 'order-' + ids.join('--');
    const trio = ids.map(key => byId.get(key));
    if (trio.length !== 3 || trio.some((e, i) => !e || (i && e.year <= trio[i-1].year))) {
      throw new Error('Expected three events in increasing year order for ' + id);
    }
    const display = permutations[rank(id) % permutations.length];
    const choices = [[0,1,2], [1,0,2], [0,2,1], [2,1,0]].map(order =>
      order.map(i => display.indexOf(i) + 1).join(' → ')
    );
    const correct = choices[0];
    choices.sort((a,b) => rank(id + a) - rank(id + b));
    return {
      id, topicId, grade, noteAnchor: trio[1].noteAnchor,
      stem: {
        en: 'Using the lesson timeline, which order runs from earliest to latest?',
        'zh-HK': '根據課文時間線，哪一項按由早至晚的次序排列？',
        'zh-CN': '根据课文时间线，哪一项按由早至晚的次序排列？',
      },
      timeline: { skill: 'sequence', eventIds: display.map(i => ids[i]) },
      options: choices.map(text => ({en: text, 'zh-HK': text, 'zh-CN': text})),
      answer: choices.indexOf(correct),
      explanation: {
        en: 'The middle event is “' + trio[1].title.en + '” (' + trio[1].yearLabel.en + '). ' + trio[1].detail.en,
        'zh-HK': '第二件事是「' + trio[1].title['zh-HK'] + '」（' + trio[1].yearLabel['zh-HK'] + '）。' + trio[1].detail['zh-HK'],
        'zh-CN': '第二件事是“' + trio[1].title['zh-CN'] + '”（' + trio[1].yearLabel['zh-CN'] + '）。' + trio[1].detail['zh-CN'],
      },
    };
  });
}
