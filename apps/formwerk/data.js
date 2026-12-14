/* Formwerk – Übungen und Workouts */
{
  const FW = (window.FW = window.FW || {});
  const plank = FW.plank;

  // Grundhaltung stehend (Seitenansicht)
  const stand = { hip: [0, 88], t: 2, h: 0, hn: [5, 81], hf: [2, 81], fn: [2, 4], ff: [-1, 4], tn: 90, eb: [-1, 0.2] };
  // Grundhaltung stehend (Frontansicht), Hände = [nah, fern]
  const standF = { hip: [0, 88], t: 0, h: 0, hn: [-18, 81], hf: [18, 81], fn: [-11, 4], ff: [11, 4], tn: -112, tf: 112, ebn: [-1, 0], ebf: [1, 0], kbn: [-1, 0], kbf: [1, 0] };
  // Vierfüßlerstand
  const quad = { hip: [-6, 48], sh: [38, 56], h: 100, hn: [40, 4], hf: [37, 4], fn: [-48, 6], ff: [-51, 6], tn: -95, kb: [0.3, -1], eb: [-1, 0] };
  // Rückenlage (Kopf links)
  const supine = { hip: [0, 10], sh: [-45, 10], h: -90, tn: 90 };

  const pushUp = plank([43.5, 57], [-81, 14]);
  const pushDown = plank([50.9, 20], [-81, 14]);
  const climb = plank([43, 58], [-81, 14]);

  // Knieliegestütz: Körper gerade von Schulter bis Knie
  const kneeHip = (S, K) => {
    const d = Math.hypot(K[0] - S[0], K[1] - S[1]);
    return [S[0] + (K[0] - S[0]) / d * 45, S[1] + (K[1] - S[1]) / d * 45];
  };

  FW.exercises = [
    // ---------- Beine & Po ----------
    {
      id: 'kniebeuge', name: 'Kniebeuge', group: 'Beine', level: 1, eq: 'Ohne Geräte', mode: 'reps',
      primary: ['Oberschenkel vorne', 'Gesäß'], secondary: ['Beinbeuger', 'Rumpf'],
      hi: ['th'], dur: 3.2, thumb: 0.55,
      keys: [
        { at: 0, ...stand, hn: [56, 132], hf: [54, 132], eb: [0, -1] },
        { at: 0.12 },
        { at: 0.55, hip: [-24, 47], t: 38, h: 22, hn: [58, 84], hf: [56, 84] },
        { at: 0.64 }
      ],
      short: 'Die Grundübung für kräftige Beine und einen stabilen Rumpf.',
      steps: [
        'Stell dich hüftbreit hin, die Fußspitzen zeigen leicht nach außen.',
        'Schieb die Hüfte nach hinten, als würdest du dich auf einen Stuhl setzen.',
        'Geh tief, bis die Oberschenkel etwa parallel zum Boden sind. Die Arme gehen zum Ausgleich nach vorne.',
        'Drück dich über die ganze Fußsohle kraftvoll zurück in den Stand.'
      ],
      breath: 'Beim Absenken einatmen, beim Hochdrücken ausatmen.',
      mistakes: ['Knie fallen nach innen', 'Fersen heben vom Boden ab', 'Rücken wird rund'],
      easier: 'Nur halb so tief gehen oder auf einen Stuhl absetzen.',
      harder: 'Unten zwei Sekunden halten oder mit Kurzhanteln.'
    },
    {
      id: 'sumo', name: 'Sumo-Kniebeuge', group: 'Beine', level: 1, eq: 'Ohne Geräte', mode: 'reps', view: 'front',
      primary: ['Innenseite Oberschenkel', 'Gesäß'], secondary: ['Oberschenkel vorne'],
      hi: ['th'], dur: 3.2, thumb: 0.55,
      keys: [
        { at: 0, ...standF, hip: [0, 85], fn: [-30, 4], ff: [30, 4], tn: -120, tf: 120, hn: [-4, 117], hf: [4, 117], ebn: [-1, -0.6], ebf: [1, -0.6] },
        { at: 0.12 },
        { at: 0.55, hip: [0, 50], hn: [-4, 82], hf: [4, 82] },
        { at: 0.64 }
      ],
      short: 'Breiter Stand für Gesäß und die Innenseite der Oberschenkel.',
      steps: [
        'Stell die Füße deutlich weiter als schulterbreit auf, Fußspitzen zeigen schräg nach außen.',
        'Falte die Hände vor der Brust, der Oberkörper bleibt aufrecht.',
        'Beug die Knie und senke die Hüfte gerade nach unten. Die Knie zeigen in Richtung der Zehen.',
        'Spann das Gesäß an und drück dich zurück nach oben.'
      ],
      breath: 'Runter einatmen, hoch ausatmen.',
      mistakes: ['Knie kippen nach innen', 'Oberkörper fällt nach vorne', 'Zu kleiner Bewegungsumfang'],
      easier: 'Weniger tief gehen.',
      harder: 'Eine Kurzhantel mit beiden Händen vor dem Körper halten.'
    },
    {
      id: 'ausfallschritt', name: 'Ausfallschritt', group: 'Beine', level: 1, eq: 'Ohne Geräte', mode: 'reps',
      primary: ['Oberschenkel vorne', 'Gesäß'], secondary: ['Beinbeuger', 'Waden'],
      hi: ['th'], dur: 3.2, thumb: 0.55,
      keys: [
        { at: 0, hip: [-6, 82], t: 2, h: 0, hn: [6, 84], hf: [4, 84], fn: [26, 4], ff: [-42, 13], tn: 90, tf: 158, eb: [-1, 0], kbn: [1, 0], kbf: [0.25, -1] },
        { at: 0.12 },
        { at: 0.55, hip: [-6, 45], t: 4, hn: [6, 47], hf: [4, 47] },
        { at: 0.64 }
      ],
      short: 'Stationärer Ausfallschritt für Beine und Gleichgewicht.',
      steps: [
        'Mach einen großen Schritt nach vorne, die hintere Ferse ist angehoben.',
        'Hände an die Hüfte, Oberkörper aufrecht.',
        'Senk das hintere Knie kontrolliert Richtung Boden, beide Knie beugen sich etwa 90 Grad.',
        'Drück dich über die vordere Ferse wieder hoch. Nach der Hälfte der Wiederholungen die Seite wechseln.'
      ],
      breath: 'Beim Absenken einatmen, beim Hochkommen ausatmen.',
      mistakes: ['Vorderes Knie schiebt weit über die Zehen', 'Oberkörper kippt nach vorne', 'Schritt zu kurz'],
      easier: 'An einer Wand oder Stuhllehne festhalten.',
      harder: 'Kurzhanteln in die Hände nehmen.'
    },
    {
      id: 'beckenheben', name: 'Beckenheben', group: 'Po', level: 1, eq: 'Matte', mode: 'reps',
      primary: ['Gesäß'], secondary: ['Beinbeuger', 'unterer Rücken'],
      hi: ['th'], dur: 3, thumb: 0.5, props: [{ type: 'mat', x0: -80, x1: 60 }],
      keys: [
        { at: 0, ...supine, hn: [8, 4], hf: [6, 4], eb: [0, 1], fn: [36, 4], ff: [34, 4], kb: [0.3, 1] },
        { at: 0.1 },
        { at: 0.5, hip: [0, 40], sh: [-31.6, 10], h: -95, hn: [24, 4], hf: [22, 4] },
        { at: 0.62 }
      ],
      short: 'Aktiviert das Gesäß und entlastet den unteren Rücken.',
      steps: [
        'Leg dich auf den Rücken, die Füße stehen hüftbreit nahe am Gesäß.',
        'Die Arme liegen neben dem Körper, die Handflächen zeigen nach unten.',
        'Drück die Fersen in den Boden und heb das Becken, bis Knie, Hüfte und Schultern eine Linie bilden.',
        'Oben das Gesäß fest anspannen, dann langsam absenken.'
      ],
      breath: 'Beim Anheben ausatmen, beim Absenken einatmen.',
      mistakes: ['Hohlkreuz oben statt Gesäßspannung', 'Füße zu weit weg', 'Zu schnelles Absenken'],
      easier: 'Weniger hoch heben und kürzer halten.',
      harder: 'Ein Bein gestreckt in der Luft halten.'
    },
    {
      id: 'wandsitzen', name: 'Wandsitzen', group: 'Beine', level: 2, eq: 'Wand', mode: 'time',
      primary: ['Oberschenkel vorne'], secondary: ['Gesäß', 'Waden'],
      hi: ['th'], dur: 4, thumb: 0, props: [{ type: 'wall', x: -32 }],
      keys: [
        { at: 0, hip: [-22, 47], t: 0, h: 0, hn: [8, 52], hf: [6, 52], fn: [21, 4], ff: [19, 4], eb: [-1, 0] },
        { at: 0.5, hip: [-22, 47.5], t: 1, h: 2 }
      ],
      short: 'Statische Übung, die die Oberschenkel richtig brennen lässt.',
      steps: [
        'Lehn dich mit dem Rücken an eine Wand, Füße etwa 50 cm vor der Wand.',
        'Rutsch an der Wand hinunter, bis die Knie etwa 90 Grad gebeugt sind.',
        'Knie über den Knöcheln, der ganze Rücken berührt die Wand.',
        'Position halten, Hände locker auf den Oberschenkeln.'
      ],
      breath: 'Ruhig und gleichmäßig weiteratmen, nicht die Luft anhalten.',
      mistakes: ['Knie weiter vorne als die Zehen', 'Hände drücken auf die Oberschenkel', 'Luft anhalten'],
      easier: 'Weniger tief rutschen.',
      harder: 'Ein Bein leicht vom Boden heben.'
    },
    {
      id: 'wadenheben', name: 'Wadenheben', group: 'Beine', level: 1, eq: 'Ohne Geräte', mode: 'reps',
      primary: ['Waden'], secondary: ['Fußmuskulatur'],
      hi: ['shin'], dur: 2, thumb: 0.5,
      keys: [
        { at: 0, ...stand, hn: [6, 80], hf: [3, 80], fn: [0, 4], ff: [-2, 4] },
        { at: 0.15 },
        { at: 0.5, hip: [2, 96], hn: [8, 88], hf: [5, 88], fn: [2, 12], ff: [0, 12], tn: 125 },
        { at: 0.62 }
      ],
      short: 'Kräftigt die Waden und stabilisiert die Sprunggelenke.',
      steps: [
        'Stell dich aufrecht hin, die Füße hüftbreit.',
        'Heb die Fersen so hoch wie möglich, das Gewicht liegt auf den Fußballen.',
        'Kurz oben halten.',
        'Langsam und kontrolliert wieder absenken.'
      ],
      breath: 'Hoch ausatmen, runter einatmen.',
      mistakes: ['Wippen statt kontrollierter Bewegung', 'Gewicht auf den Außenkanten', 'Zu kleiner Bewegungsumfang'],
      easier: 'An einer Wand festhalten.',
      harder: 'Auf einer Treppenstufe oder einbeinig.'
    },
    {
      id: 'sprungkniebeuge', name: 'Sprungkniebeuge', group: 'Ganzkörper', level: 3, eq: 'Ohne Geräte', mode: 'reps',
      primary: ['Oberschenkel vorne', 'Gesäß'], secondary: ['Waden', 'Herz-Kreislauf'],
      hi: ['th'], dur: 1.9, thumb: 0.62,
      keys: [
        { at: 0, ...stand, hn: [6, 82], hf: [3, 82] },
        { at: 0.32, hip: [-22, 50], t: 40, h: 22, hn: [-28, 66], hf: [-30, 66], eb: [-1, 0.5] },
        { at: 0.6, hip: [2, 112], t: 4, h: 0, hn: [30, 400], hf: [26, 400], fn: [4, 26], ff: [2, 26], tn: 165, eb: [-1, 0] },
        { at: 0.78, hip: [0, 80], t: 12, hn: [26, 104], hf: [24, 104], fn: [2, 4], ff: [-1, 4], tn: 90 }
      ],
      short: 'Explosive Kniebeuge mit Sprung, treibt den Puls hoch.',
      steps: [
        'Starte schulterbreit in einer normalen Kniebeuge.',
        'Hol mit den Armen Schwung nach hinten.',
        'Spring explosiv nach oben, die Arme schwingen über den Kopf.',
        'Lande weich auf den Fußballen und geh direkt in die nächste Kniebeuge.'
      ],
      breath: 'Beim Absprung ausatmen.',
      mistakes: ['Harte Landung mit gestreckten Knien', 'Knie fallen bei der Landung nach innen', 'Rücken rund in der Hocke'],
      easier: 'Normale Kniebeuge mit schnellem Fersenheben.',
      harder: 'Höher springen und unten kurz halten.'
    },

    // ---------- Oberkörper ----------
    {
      id: 'liegestuetz', name: 'Liegestütz', group: 'Brust', level: 2, eq: 'Ohne Geräte', mode: 'reps',
      primary: ['Brust', 'Trizeps'], secondary: ['Schultern', 'Rumpf'],
      hi: ['torso', 'ua'], dur: 2.6, thumb: 0.5, props: [{ type: 'mat', x0: -100, x1: 70 }],
      keys: [
        { at: 0, ...pushUp, hn: [44, 3], hf: [42, 3], tn: 165, eb: [-0.6, 1], kb: [0, -1] },
        { at: 0.1 },
        { at: 0.5, ...pushDown },
        { at: 0.6 }
      ],
      short: 'Der Klassiker für Brust, Schultern und Arme.',
      steps: [
        'Hände etwas breiter als schulterbreit unter die Schultern setzen.',
        'Körper von Kopf bis Fersen in eine gerade Linie bringen, Bauch und Gesäß anspannen.',
        'Beug die Arme und senk die Brust bis knapp über den Boden. Ellbogen zeigen schräg nach hinten.',
        'Drück dich kraftvoll zurück, bis die Arme gestreckt sind.'
      ],
      breath: 'Runter einatmen, hoch ausatmen.',
      mistakes: ['Hüfte hängt durch', 'Ellbogen zeigen weit zur Seite', 'Kopf fällt nach unten'],
      easier: 'Knieliegestütz oder Hände auf einer Bank.',
      harder: 'Füße erhöht ablegen oder langsam absenken.'
    },
    {
      id: 'knieliegestuetz', name: 'Knieliegestütz', group: 'Brust', level: 1, eq: 'Matte', mode: 'reps',
      primary: ['Brust', 'Trizeps'], secondary: ['Schultern'],
      hi: ['torso', 'ua'], dur: 2.6, thumb: 0.5, props: [{ type: 'mat', x0: -80, x1: 70 }],
      keys: [
        { at: 0, hip: kneeHip([41, 57], [-30, 5]), sh: [41, 57], h: 100, hn: [46, 3], hf: [44, 3], fn: [-68, 20], ff: [-66, 18], tn: -100, kb: [0, -1], eb: [-0.6, 1] },
        { at: 0.1 },
        { at: 0.5, hip: kneeHip([54, 18], [-30, 5]), sh: [54, 18] },
        { at: 0.6 }
      ],
      short: 'Leichtere Liegestütz-Variante zum Kraftaufbau.',
      steps: [
        'Geh in den Vierfüßlerstand und setz die Knie etwas weiter hinten ab.',
        'Hände unter den Schultern, Körper gerade von Kopf bis Knie.',
        'Senk die Brust kontrolliert Richtung Boden.',
        'Drück dich zurück nach oben, ohne die Hüfte abknicken zu lassen.'
      ],
      breath: 'Runter einatmen, hoch ausatmen.',
      mistakes: ['Gesäß ragt nach oben', 'Nur der Kopf geht nach unten', 'Ellbogen weit nach außen'],
      easier: 'Hände an eine Wand stützen.',
      harder: 'Wechsel auf normale Liegestütze.'
    },
    {
      id: 'dips', name: 'Trizeps-Dips', group: 'Arme', level: 2, eq: 'Stuhl', mode: 'reps',
      primary: ['Trizeps'], secondary: ['Brust', 'Schultern'],
      hi: ['ua'], dur: 2.6, thumb: 0.5, props: [{ type: 'chair', x: -46, y: 46, w: 34, back: 44 }],
      keys: [
        { at: 0, hip: [-6, 57], sh: [-8, 101], h: 0, hn: [-16, 49], hf: [-18, 49], fn: [34, 4], ff: [32, 4], tn: 90, eb: [-1, 0.3], kb: [0.3, 1] },
        { at: 0.1 },
        { at: 0.5, hip: [4, 32], sh: [6, 76] },
        { at: 0.6 }
      ],
      short: 'Kräftigt die Rückseite der Oberarme, nur mit einem Stuhl.',
      steps: [
        'Setz dich auf die Kante eines stabilen Stuhls, Hände neben der Hüfte, Finger zeigen nach vorne.',
        'Rutsch mit dem Gesäß vor die Sitzfläche, Füße stehen vor dir.',
        'Beug die Arme und senk den Körper, bis die Oberarme etwa waagrecht sind.',
        'Drück dich über die Handballen wieder nach oben.'
      ],
      breath: 'Runter einatmen, hoch ausatmen.',
      mistakes: ['Schultern ziehen zu den Ohren', 'Gesäß entfernt sich weit vom Stuhl', 'Zu tief gehen'],
      easier: 'Füße näher zum Stuhl stellen.',
      harder: 'Beine strecken.'
    },
    {
      id: 'schulterdruecken', name: 'Schulterdrücken', group: 'Schultern', level: 1, eq: 'Kurzhanteln', mode: 'reps', view: 'front', db: true,
      primary: ['Schultern'], secondary: ['Trizeps', 'oberer Rücken'],
      hi: ['ua'], dur: 2.6, thumb: 0.5,
      keys: [
        { at: 0, ...standF, hn: [-31, 138], hf: [31, 138], ebn: [-1, -1], ebf: [1, -1] },
        { at: 0.1 },
        { at: 0.5, hn: [-18, 188], hf: [18, 188] },
        { at: 0.6 }
      ],
      short: 'Baut kräftige, stabile Schultern auf.',
      steps: [
        'Stell dich hüftbreit hin, Kurzhanteln auf Schulterhöhe, Handflächen nach vorne.',
        'Bauch anspannen, kein Hohlkreuz.',
        'Drück die Hanteln über den Kopf, bis die Arme fast gestreckt sind.',
        'Langsam zurück auf Schulterhöhe senken.'
      ],
      breath: 'Hoch ausatmen, runter einatmen.',
      mistakes: ['Hohlkreuz beim Drücken', 'Arme ganz durchstrecken', 'Schwung aus den Beinen'],
      easier: 'Leichtere Hanteln oder im Sitzen.',
      harder: 'Oben eine Sekunde halten.'
    },
    {
      id: 'bizepscurls', name: 'Bizeps-Curls', group: 'Arme', level: 1, eq: 'Kurzhanteln', mode: 'reps', db: true,
      primary: ['Bizeps'], secondary: ['Unterarme'],
      hi: ['ua', 'fa'], dur: 2.4, thumb: 0.5,
      keys: [
        { at: 0, ...stand, hn: [4, 80], hf: [1, 80], eb: [-1, -0.3] },
        { at: 0.1 },
        { at: 0.5, hn: [16, 126], hf: [13, 126], eb: [-0.3, -1] },
        { at: 0.6 }
      ],
      short: 'Isolierte Übung für die Vorderseite der Oberarme.',
      steps: [
        'Stell dich aufrecht hin, Kurzhanteln seitlich, Handflächen nach vorne.',
        'Oberarme bleiben fest am Körper.',
        'Beug die Arme und führ die Hanteln Richtung Schultern.',
        'Langsam wieder absenken, bis die Arme fast gestreckt sind.'
      ],
      breath: 'Hoch ausatmen, runter einatmen.',
      mistakes: ['Schwung mit dem Oberkörper', 'Ellbogen wandern nach vorne', 'Zu schnelles Absenken'],
      easier: 'Leichtere Hanteln oder abwechselnd pro Arm.',
      harder: 'Drei Sekunden absenken.'
    },
    {
      id: 'rudern', name: 'Vorgebeugtes Rudern', group: 'Rücken', level: 2, eq: 'Kurzhanteln', mode: 'reps', db: true,
      primary: ['oberer Rücken', 'Latissimus'], secondary: ['Bizeps', 'hintere Schultern'],
      hi: ['torso', 'ua'], dur: 2.6, thumb: 0.5,
      keys: [
        { at: 0, hip: [-14, 82], t: 66, h: 72, hn: [30, 52], hf: [28, 52], fn: [4, 4], ff: [1, 4], eb: [-1, 0], kb: [1, 0] },
        { at: 0.1 },
        { at: 0.5, hn: [4, 80], hf: [2, 80], eb: [-1, 0.5] },
        { at: 0.6 }
      ],
      short: 'Stärkt den Rücken und verbessert die Haltung.',
      steps: [
        'Knie leicht beugen, Oberkörper mit geradem Rücken nach vorne neigen.',
        'Die Hanteln hängen unter den Schultern.',
        'Zieh die Ellbogen nah am Körper nach hinten oben, Schulterblätter zusammen.',
        'Kontrolliert wieder absenken.'
      ],
      breath: 'Beim Ziehen ausatmen, beim Absenken einatmen.',
      mistakes: ['Runder Rücken', 'Oberkörper richtet sich auf', 'Ziehen nur mit den Armen'],
      easier: 'Eine Hand auf einer Bank abstützen.',
      harder: 'Oben zwei Sekunden halten.'
    },
    {
      id: 'seitheben', name: 'Seitheben', group: 'Schultern', level: 1, eq: 'Kurzhanteln', mode: 'reps', view: 'front', db: true,
      primary: ['seitliche Schultern'], secondary: ['oberer Rücken'],
      hi: ['ua'], dur: 2.6, thumb: 0.5,
      keys: [
        { at: 0, ...standF, hn: [-19, 82], hf: [19, 82] },
        { at: 0.1 },
        { at: 0.5, hn: [-66, 130], hf: [66, 130], ebn: [0, 1], ebf: [0, 1] },
        { at: 0.6 }
      ],
      short: 'Formt breite, runde Schultern.',
      steps: [
        'Stell dich aufrecht hin, Hanteln seitlich am Körper.',
        'Arme leicht gebeugt lassen.',
        'Heb die Arme seitlich bis auf Schulterhöhe.',
        'Langsam und kontrolliert wieder senken.'
      ],
      breath: 'Hoch ausatmen, runter einatmen.',
      mistakes: ['Schultern ziehen nach oben', 'Höher als Schulterhöhe heben', 'Schwung aus dem Körper'],
      easier: 'Leichtere Hanteln oder ohne Gewicht.',
      harder: 'Oben eine Sekunde halten.'
    },

    // ---------- Rumpf ----------
    {
      id: 'unterarmstuetz', name: 'Unterarmstütz', group: 'Bauch', level: 1, eq: 'Matte', mode: 'time',
      primary: ['Rumpf', 'gerade Bauchmuskeln'], secondary: ['Schultern', 'Gesäß'],
      hi: ['torso'], dur: 4, thumb: 0, props: [{ type: 'mat', x0: -105, x1: 80 }],
      keys: [
        { at: 0, ...plank([38, 33], [-90, 14]), h: 100, hn: [65, 5], hf: [63, 5], tn: 165, eb: [-0.4, -1], kb: [0, -1] },
        { at: 0.5, ...plank([38, 34], [-90, 14]) }
      ],
      short: 'Die beste Übung für einen stabilen Rumpf.',
      steps: [
        'Stütz dich auf die Unterarme, Ellbogen direkt unter den Schultern.',
        'Stell die Füße hüftbreit auf die Zehenspitzen.',
        'Heb den Körper an, bis er von Kopf bis Fersen eine gerade Linie bildet.',
        'Bauch und Gesäß anspannen und die Position halten.'
      ],
      breath: 'Ruhig weiteratmen.',
      mistakes: ['Hüfte hängt durch', 'Gesäß ragt nach oben', 'Kopf in den Nacken'],
      easier: 'Knie auf dem Boden ablegen.',
      harder: 'Abwechselnd ein Bein anheben.'
    },
    {
      id: 'crunches', name: 'Crunches', group: 'Bauch', level: 1, eq: 'Matte', mode: 'reps',
      primary: ['gerade Bauchmuskeln'], secondary: ['schräge Bauchmuskeln'],
      hi: ['torso'], dur: 2.4, thumb: 0.5, props: [{ type: 'mat', x0: -80, x1: 55 }],
      keys: [
        { at: 0, ...supine, hn: [-52, 22], hf: [-54, 22], eb: [0.4, 1], fn: [30, 4], ff: [28, 4], kb: [0.2, 1] },
        { at: 0.1 },
        { at: 0.5, hip: [0, 10], t: -70, arch: 5, h: -50, hn: [-46, 44], hf: [-48, 44] },
        { at: 0.6 }
      ],
      short: 'Gezieltes Training für die geraden Bauchmuskeln.',
      steps: [
        'Leg dich auf den Rücken, Knie gebeugt, Füße flach am Boden.',
        'Fingerspitzen an die Schläfen, Ellbogen zeigen zur Seite.',
        'Roll den Oberkörper ein Stück auf, bis die Schulterblätter abheben.',
        'Langsam wieder ablegen, der untere Rücken bleibt am Boden.'
      ],
      breath: 'Beim Aufrollen ausatmen.',
      mistakes: ['Am Kopf ziehen', 'Mit Schwung hochkommen', 'Kinn auf die Brust drücken'],
      easier: 'Arme gestreckt neben den Knien vorbeiführen.',
      harder: 'Oben kurz halten oder Beine anheben.'
    },
    {
      id: 'mountainclimbers', name: 'Mountain Climbers', group: 'Bauch', level: 2, eq: 'Ohne Geräte', mode: 'time',
      primary: ['Rumpf', 'Hüftbeuger'], secondary: ['Schultern', 'Herz-Kreislauf'],
      hi: ['torso', 'th'], dur: 0.9, thumb: 0,
      keys: [
        { at: 0, ...climb, hn: [44, 3], hf: [42, 3], fn: [-14, 22], ff: [-81, 14], tn: 150, tf: 165, eb: [-1, 0], kbn: [1, -0.3], kbf: [0, -1] },
        { at: 0.5, fn: [-81, 14], ff: [-14, 22], tn: 165, tf: 150, kbn: [0, -1], kbf: [1, -0.3] }
      ],
      short: 'Schnelle Ganzkörperübung für Rumpf und Ausdauer.',
      steps: [
        'Start im hohen Stütz, Hände unter den Schultern.',
        'Zieh ein Knie zügig Richtung Brust.',
        'Wechsle die Beine im schnellen Rhythmus, als würdest du laufen.',
        'Die Hüfte bleibt tief und ruhig.'
      ],
      breath: 'Gleichmäßig und schnell im Rhythmus atmen.',
      mistakes: ['Hüfte schießt nach oben', 'Schultern wandern hinter die Hände', 'Füße tippen nur kurz an'],
      easier: 'Langsames Knieziehen ohne Sprung.',
      harder: 'Tempo erhöhen.'
    },
    {
      id: 'beinheben', name: 'Beinheben', group: 'Bauch', level: 2, eq: 'Matte', mode: 'reps',
      primary: ['untere Bauchmuskeln'], secondary: ['Hüftbeuger'],
      hi: ['torso', 'th'], dur: 3, thumb: 0.5, props: [{ type: 'mat', x0: -80, x1: 100 }],
      keys: [
        { at: 0, ...supine, hn: [6, 4], hf: [4, 4], eb: [0, 1], fn: [200, 14], ff: [200, 14], tn: 10, kb: [0.3, 1] },
        { at: 0.1 },
        { at: 0.5, fn: [12, 200], ff: [10, 200], tn: 80, kb: [1, 0.2] },
        { at: 0.6 }
      ],
      short: 'Trainiert besonders den unteren Bauch.',
      steps: [
        'Leg dich auf den Rücken, Arme neben dem Körper, Handflächen nach unten.',
        'Beine gestreckt und geschlossen.',
        'Heb die Beine langsam, bis sie senkrecht nach oben zeigen.',
        'Senk sie kontrolliert ab, ohne den Boden zu berühren.'
      ],
      breath: 'Beim Heben ausatmen, beim Senken einatmen.',
      mistakes: ['Hohlkreuz beim Absenken', 'Beine fallen schnell runter', 'Schwung holen'],
      easier: 'Knie leicht beugen.',
      harder: 'Ganz langsam absenken.'
    },
    {
      id: 'birddog', name: 'Bird Dog', group: 'Rücken', level: 1, eq: 'Matte', mode: 'time',
      primary: ['unterer Rücken', 'Rumpf'], secondary: ['Gesäß', 'Schultern'],
      hi: ['torso'], dur: 4.4, thumb: 0.25, props: [{ type: 'mat', x0: -95, x1: 100 }],
      keys: [
        { at: 0, ...quad },
        { at: 0.08 },
        { at: 0.25, hn: [240, 80], ff: [-240, 70], tf: 175, h: 95 },
        { at: 0.37, hn: [40, 4], ff: [-51, 6], tf: -95, h: 100 },
        { at: 0.5 },
        { at: 0.58 },
        { at: 0.75, hf: [240, 80], fn: [-240, 70], tn: 175, h: 95 },
        { at: 0.87, hf: [37, 4], fn: [-48, 6], tn: -95, h: 100 }
      ],
      short: 'Stärkt den Rücken und verbessert die Körperspannung.',
      steps: [
        'Geh in den Vierfüßlerstand, Hände unter den Schultern, Knie unter der Hüfte.',
        'Streck einen Arm nach vorne und das gegenüberliegende Bein nach hinten.',
        'Arm, Rücken und Bein bilden eine Linie, das Becken bleibt gerade.',
        'Zurück in die Ausgangsposition, dann Seite wechseln.'
      ],
      breath: 'Beim Strecken ausatmen.',
      mistakes: ['Becken kippt zur Seite', 'Bein zu hoch, Hohlkreuz', 'Zu schnell'],
      easier: 'Nur den Arm oder nur das Bein strecken.',
      harder: 'Gestreckte Position drei Sekunden halten.'
    },
    {
      id: 'superman', name: 'Superman', group: 'Rücken', level: 1, eq: 'Matte', mode: 'reps',
      primary: ['unterer Rücken'], secondary: ['Gesäß', 'hintere Schultern'],
      hi: ['torso'], dur: 3, thumb: 0.5, props: [{ type: 'mat', x0: -100, x1: 110 }],
      keys: [
        { at: 0, hip: [0, 10], sh: [45, 10], h: 90, hn: [100, 8], hf: [98, 8], eb: [0, 1], fn: [-84, 10], ff: [-82, 10], tn: -100, kb: [0, -1] },
        { at: 0.12 },
        { at: 0.5, sh: [42, 26], h: 70, arch: -5, hn: [94, 46], hf: [92, 46], fn: [-80, 30], ff: [-78, 30] },
        { at: 0.64 }
      ],
      short: 'Kräftigt die gesamte Rückseite des Körpers.',
      steps: [
        'Leg dich auf den Bauch, Arme gestreckt nach vorne.',
        'Blick zum Boden, der Nacken bleibt lang.',
        'Heb Arme, Brust und Beine gleichzeitig ein Stück an.',
        'Kurz halten und langsam wieder ablegen.'
      ],
      breath: 'Beim Anheben ausatmen.',
      mistakes: ['Kopf in den Nacken', 'Zu hoch reißen', 'Ruckartige Bewegung'],
      easier: 'Nur Arme oder nur Beine anheben.',
      harder: 'Oben drei Sekunden halten.'
    },

    // ---------- Ausdauer ----------
    {
      id: 'hampelmann', name: 'Hampelmann', group: 'Ganzkörper', level: 1, eq: 'Ohne Geräte', mode: 'time', view: 'front',
      primary: ['Herz-Kreislauf'], secondary: ['Waden', 'Schultern'],
      hi: [], dur: 1.2, thumb: 0.5,
      keys: [
        { at: 0, ...standF, fn: [-9, 4], ff: [9, 4], hn: [-40, -200], hf: [40, -200] },
        { at: 0.25, hip: [0, 96], fn: [-22, 14], ff: [22, 14], hn: [-300, 150], hf: [300, 150] },
        { at: 0.5, hip: [0, 86], fn: [-34, 4], ff: [34, 4], hn: [-60, 500], hf: [60, 500] },
        { at: 0.75, hip: [0, 96], fn: [-22, 14], ff: [22, 14], hn: [-300, 150], hf: [300, 150] }
      ],
      short: 'Wärmt den ganzen Körper auf und bringt den Puls hoch.',
      steps: [
        'Stell dich aufrecht hin, Füße zusammen, Arme seitlich.',
        'Spring in eine Grätsche und führ die Arme seitlich über den Kopf.',
        'Spring zurück in die Ausgangsposition.',
        'Locker und federnd auf den Fußballen bleiben.'
      ],
      breath: 'Gleichmäßig im Rhythmus atmen.',
      mistakes: ['Landung auf den Fersen', 'Arme nur halb hoch', 'Knie durchgestreckt'],
      easier: 'Seitliche Schritte statt Sprünge.',
      harder: 'Tempo erhöhen.'
    },
    {
      id: 'hoheknie', name: 'Hohe Knie', group: 'Ganzkörper', level: 2, eq: 'Ohne Geräte', mode: 'time',
      primary: ['Herz-Kreislauf', 'Hüftbeuger'], secondary: ['Waden', 'Rumpf'],
      hi: ['th'], dur: 0.8, thumb: 0,
      keys: [
        { at: 0, hip: [0, 90], t: 0, h: 0, fn: [40, 50], ff: [0, 8], tn: 140, tf: 125, hn: [-22, 104], hf: [30, 122], ebn: [0, -1], ebf: [0, -1], kbn: [1, 0], kbf: [1, 0] },
        { at: 0.25, hip: [0, 88], fn: [3, 6], ff: [3, 6], tn: 120, tf: 120, hn: [4, 108], hf: [4, 108] },
        { at: 0.5, hip: [0, 90], fn: [0, 8], ff: [40, 50], tn: 125, tf: 140, hn: [30, 122], hf: [-22, 104] },
        { at: 0.75, hip: [0, 88], fn: [3, 6], ff: [3, 6], tn: 120, tf: 120, hn: [4, 108], hf: [4, 108] }
      ],
      short: 'Laufen auf der Stelle mit hochgezogenen Knien.',
      steps: [
        'Stell dich aufrecht hin, Füße hüftbreit.',
        'Zieh abwechselnd die Knie bis auf Hüfthöhe.',
        'Die Arme schwingen gegengleich mit.',
        'Bleib auf den Fußballen und halte den Oberkörper aufrecht.'
      ],
      breath: 'Schnell und gleichmäßig atmen.',
      mistakes: ['Knie nur halb hoch', 'Oberkörper lehnt nach hinten', 'Landung auf den Fersen'],
      easier: 'Marschieren mit hohen Knien.',
      harder: 'Tempo erhöhen.'
    },
    {
      id: 'burpees', name: 'Burpees', group: 'Ganzkörper', level: 3, eq: 'Ohne Geräte', mode: 'time',
      primary: ['Ganzkörper', 'Herz-Kreislauf'], secondary: ['Brust', 'Beine'],
      hi: [], dur: 3.4, thumb: 0.42,
      keys: [
        { at: 0, ...stand },
        { at: 0.16, hip: [-18, 34], t: 70, h: 80, hn: [38, 4], hf: [36, 4], eb: [-1, 0], fn: [2, 4], ff: [-1, 4] },
        { at: 0.34, ...pushUp, h: undefined, hn: [44, 3], hf: [42, 3], tn: 165, kb: [0, -1] },
        { at: 0.48 },
        { at: 0.64, hip: [-18, 34], t: 70, h: 80, hn: [38, 4], hf: [36, 4], fn: [2, 4], ff: [-1, 4], tn: 90, kb: [1, 0] },
        { at: 0.82, hip: [0, 108], t: 2, h: 0, hn: [26, 400], hf: [22, 400], fn: [3, 22], ff: [0, 22], tn: 165 }
      ],
      short: 'Die Ganzkörperübung, die alles fordert.',
      steps: [
        'Aus dem Stand in die Hocke gehen und die Hände vor den Füßen aufsetzen.',
        'Füße nach hinten in den Liegestütz springen, Körper gerade.',
        'Füße wieder zu den Händen springen.',
        'Explosiv nach oben springen, Arme über den Kopf.'
      ],
      breath: 'Beim Sprung nach oben ausatmen.',
      mistakes: ['Hüfte hängt im Stütz durch', 'Harte Landung', 'Rücken rund beim Aufrichten'],
      easier: 'Füße nacheinander zurück setzen, ohne Sprung.',
      harder: 'Liegestütz im Stütz einbauen.'
    },

    // ---------- Mobilität ----------
    {
      id: 'katzekuh', name: 'Katze-Kuh', group: 'Mobilität', level: 1, eq: 'Matte', mode: 'time',
      primary: ['Wirbelsäule'], secondary: ['Rumpf', 'Nacken'],
      hi: ['torso'], dur: 5, thumb: 0.5, props: [{ type: 'mat', x0: -75, x1: 70 }],
      keys: [
        { at: 0, ...quad, arch: -7, h: 62, hn: [39, 2], hf: [36, 2] },
        { at: 0.12 },
        { at: 0.5, arch: 11, h: 150, hip: [-6, 47] },
        { at: 0.62 }
      ],
      short: 'Sanfte Mobilisation für einen beweglichen Rücken.',
      steps: [
        'Geh in den Vierfüßlerstand, Hände unter den Schultern, Knie unter der Hüfte.',
        'Kuh: Lass den Bauch sinken, heb Brustbein und Blick nach vorne.',
        'Katze: Mach einen runden Rücken, Kinn zur Brust.',
        'Fließend und langsam zwischen beiden Positionen wechseln.'
      ],
      breath: 'Bei der Kuh einatmen, bei der Katze ausatmen.',
      mistakes: ['Zu schnell', 'Arme beugen', 'Bewegung nur im Nacken'],
      easier: 'Kleinerer Bewegungsumfang.',
      harder: 'Jede Position drei Atemzüge halten.'
    },
    {
      id: 'kindhaltung', name: 'Kindhaltung', group: 'Mobilität', level: 1, eq: 'Matte', mode: 'time',
      primary: ['unterer Rücken'], secondary: ['Schultern', 'Hüfte'],
      hi: ['torso'], dur: 5, thumb: 0, legsBack: true, props: [{ type: 'mat', x0: -50, x1: 100 }],
      keys: [
        { at: 0, hip: [-16, 30], t: 96, h: 125, hn: [79, 5], hf: [77, 5], eb: [0, 1], fn: [-22, 5], ff: [-24, 5], tn: -95, kb: [1, -0.2] },
        { at: 0.5, hip: [-16, 31.5], t: 95, h: 124 }
      ],
      short: 'Entspannende Dehnung für Rücken und Hüfte.',
      steps: [
        'Knie dich hin, die großen Zehen berühren sich.',
        'Setz das Gesäß auf die Fersen.',
        'Leg den Oberkörper nach vorne ab, die Stirn auf die Matte.',
        'Arme lang nach vorne strecken und entspannt halten.'
      ],
      breath: 'Tief in den Rücken atmen.',
      mistakes: ['Gesäß hebt von den Fersen ab', 'Schultern hochgezogen', 'Flach atmen'],
      easier: 'Ein Kissen unter Stirn oder Gesäß legen.',
      harder: 'Hände seitlich nach links und rechts wandern lassen.'
    },
    {
      id: 'hueftbeuger', name: 'Hüftbeuger-Dehnung', group: 'Mobilität', level: 1, eq: 'Matte', mode: 'time',
      primary: ['Hüftbeuger'], secondary: ['Oberschenkel vorne'],
      hi: ['thN'], dur: 5, thumb: 0.5, props: [{ type: 'mat', x0: -85, x1: 60 }],
      keys: [
        { at: 0, hip: [-2, 42], t: 0, h: 0, fn: [-70, 8], ff: [40, 4], tn: -100, tf: 90, kbn: [0, -1], kbf: [1, 0.3], hn: [-6, 186], hf: [36, 52], ebn: [-1, 0], ebf: [-1, 0] },
        { at: 0.12 },
        { at: 0.5, hip: [8, 38], t: -6, h: -4 },
        { at: 0.62 }
      ],
      short: 'Öffnet die Hüfte, ideal nach langem Sitzen.',
      steps: [
        'Knie dich in einen Ausfallschritt, das hintere Knie liegt auf der Matte.',
        'Das vordere Knie ist über dem Knöchel.',
        'Schieb die Hüfte langsam nach vorne, bis du vorne an der Hüfte eine Dehnung spürst.',
        'Den Arm auf der Seite des hinteren Beins nach oben strecken. Danach Seite wechseln.'
      ],
      breath: 'Ruhig ausatmen und mit jedem Atemzug etwas tiefer gehen.',
      mistakes: ['Hohlkreuz', 'Vorderes Knie schiebt weit nach vorne', 'Wippen'],
      easier: 'Arme an der Hüfte lassen.',
      harder: 'Hinteren Fuß mit der Hand greifen.'
    }
  ];

  // Workouts: Übung + Zeit (s) oder Wiederholungen, mehrere Runden
  FW.workouts = [
    {
      id: 'start', name: 'Ganzkörper Start', level: 1, rounds: 2, focus: 'Ganzkörper',
      text: 'Der sanfte Einstieg: alle großen Muskelgruppen in einer Einheit.',
      items: [['kniebeuge', 'r', 12], ['knieliegestuetz', 'r', 10], ['beckenheben', 'r', 15], ['birddog', 't', 40], ['unterarmstuetz', 't', 30], ['hampelmann', 't', 40]]
    },
    {
      id: 'rumpf', name: 'Starker Rumpf', level: 2, rounds: 2, focus: 'Bauch & Rücken',
      text: 'Bauch und Rücken gezielt kräftigen, für bessere Haltung.',
      items: [['unterarmstuetz', 't', 40], ['crunches', 'r', 15], ['beinheben', 'r', 12], ['mountainclimbers', 't', 30], ['superman', 'r', 12], ['birddog', 't', 40]]
    },
    {
      id: 'beine', name: 'Beine & Po', level: 2, rounds: 2, focus: 'Unterkörper',
      text: 'Kräftige Beine und ein starkes Gesäß.',
      items: [['kniebeuge', 'r', 15], ['ausfallschritt', 'r', 20], ['beckenheben', 'r', 20], ['sumo', 'r', 15], ['wadenheben', 'r', 20], ['wandsitzen', 't', 45]]
    },
    {
      id: 'oberkoerper', name: 'Oberkörper ohne Geräte', level: 2, rounds: 3, focus: 'Brust, Arme, Schultern',
      text: 'Brust, Arme und Rücken, nur mit dem eigenen Körpergewicht.',
      items: [['liegestuetz', 'r', 10], ['dips', 'r', 12], ['superman', 'r', 12], ['unterarmstuetz', 't', 40]]
    },
    {
      id: 'hiit', name: 'HIIT Kurz & Hart', level: 3, rounds: 3, focus: 'Ausdauer', rest: 15,
      text: 'Kurze, intensive Intervalle für maximale Ausdauer.',
      items: [['burpees', 't', 30], ['hoheknie', 't', 30], ['sprungkniebeuge', 't', 30], ['mountainclimbers', 't', 30], ['hampelmann', 't', 30]]
    },
    {
      id: 'morgen', name: 'Mobility am Morgen', level: 1, rounds: 1, focus: 'Beweglichkeit', rest: 10,
      text: 'Sanft wach werden: Rücken und Hüfte mobilisieren.',
      items: [['katzekuh', 't', 60], ['kindhaltung', 't', 45], ['hueftbeuger', 't', 60], ['birddog', 't', 40], ['beckenheben', 'r', 12]]
    },
    {
      id: 'hanteln', name: 'Kurzhantel Kraft', level: 2, rounds: 3, focus: 'Kraft',
      text: 'Ganzkörper-Krafttraining mit einem Paar Kurzhanteln.',
      items: [['schulterdruecken', 'r', 12], ['rudern', 'r', 12], ['bizepscurls', 'r', 12], ['seitheben', 'r', 12], ['kniebeuge', 'r', 15]]
    }
  ];

  // KI-Videos (ohne Ton, nahtlos geloopt). bg = Hintergrundfarbe oben/unten, damit die Bühne randlos wirkt.
  FW.videos = {
    ausfallschritt: { src: 'videos/ausfallschritt.mp4', poster: 'videos/ausfallschritt.jpg', thumb: 'videos/ausfallschritt-thumb.jpg', bg: ['#aaa397', '#c6c4bf'] },
    burpees: { src: 'videos/burpees.mp4', poster: 'videos/burpees.jpg', thumb: 'videos/burpees-thumb.jpg', bg: ['#bab8b1', '#cac9c3'] },
    hampelmann: { src: 'videos/hampelmann.mp4', poster: 'videos/hampelmann.jpg', thumb: 'videos/hampelmann-thumb.jpg', bg: ['#b7aca4', '#cac7c1'] },
    unterarmstuetz: { src: 'videos/unterarmstuetz.mp4', poster: 'videos/unterarmstuetz.jpg', thumb: 'videos/unterarmstuetz-thumb.jpg', bg: ['#b2afa5', '#bebcb6'] }
  };
}
