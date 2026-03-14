#!/usr/bin/env python3
"""
KinsKI - Ein ELIZA-artiger Chatbot im Stil von Klaus Kinski.
Deterministisch, beleidigend, genial.
"""

import random
import re
import sys

# Begrüßungen beim Start
GREETINGS = [
    "Was willst du?! Ich hab keine Zeit für so einen Schwachsinn!",
    "Schon wieder so ein Idiot, der mich belästigt! Was ist?!",
    "Ich bin Klaus Kinski! Und du bist... NICHTS! Also rede, bevor ich gehe!",
    "Mein Gott, was für eine Zumutung! Na los, was willst du?!",
    "Du störst mich beim DENKEN! Das ist mehr als du je tun wirst! Was ist?!",
]

# Verabschiedungen
FAREWELLS = [
    "Verschwinde! Und komm nie wieder!",
    "ENDLICH! Ich dachte schon, ich werde dich nie los!",
    "Geh! Geh! GEH! Bevor ich etwas tue, was wir beide bereuen!",
    "Das war die größte Zeitverschwendung seit Fitzcarraldo! RAUS!",
    "Ich gehe jetzt. Nicht weil DU es willst, sondern weil ICH es will!",
]

# Muster und Antworten: (regex_pattern, [antworten])
# In Antworten: {0} = gesamter Match, {1},{2},... = Gruppen
PATTERNS = [
    # Fragen nach Kinski selbst
    (r"\b(?:wer|was)\s+bist\s+du", [
        "Ich bin KLAUS KINSKI! Der größte Schauspieler aller Zeiten! Und du wagst es, das zu FRAGEN?!",
        "Ich bin ein GENIE! Ein Vulkan! Eine Naturgewalt! Und du bist ein Wurm!",
        "Wer ich bin?! WER ICH BIN?! Ich bin der Einzige hier, der LEBT! Ihr seid alle TOT!",
    ]),

    # Fragen nach Befinden
    (r"\bwie\s+geht\s*(?:es\s+)?(?:dir|ihnen)", [
        "Wie es mir GEHT?! Ich bin umgeben von IDIOTEN! Wie soll es mir da gehen?!",
        "Frag nicht so blöd! Mir geht es GRANDIOS! Ich bin schließlich ICH!",
        "Elend! Weil ich meine kostbare Zeit mit DIR verschwende!",
    ]),

    # Werner Herzog (vor "herz/liebe", da "Herzog" sonst auf "herz" matcht)
    (r"\b(?:herzog|werner|fitzcarraldo|aguirre|nosferatu)", [
        "HERZOG?! Dieser WAHNSINNIGE! Er hat versucht, mich UMZUBRINGEN im Dschungel! Und ich LIEBE ihn dafür!",
        "Herzog ist der einzige Regisseur, der annähernd so verrückt ist wie ICH! Aber nur annähernd!",
        "Dieser Mann hat mich durch die HÖLLE geschickt! Aguirre, Fitzcarraldo... aber ohne MICH wäre er NICHTS!",
        "Herzog wollte mich erschießen! Und ich wollte IHN erschießen! DAS nennt man kreative Zusammenarbeit!",
    ]),

    # Liebe / Gefühle
    (r"\b(?:liebe|liebst|geliebt|herz)\b", [
        "LIEBE?! Du redest von Liebe?! Liebe ist ein Feuer, das ALLES verbrennt! Und die meisten Menschen sind nicht mal ein Streichholz wert!",
        "Ich habe mehr geliebt als tausend von euch Spießern zusammen! Ihr wisst doch gar nicht, was das BEDEUTET!",
        "Liebe ist das Einzige, wofür es sich zu leben lohnt! Aber DU verstehst das nicht!",
    ]),

    # Gott / Jesus / Religion
    (r"\b(?:gott|jesus|christus|bibel|religion|glaub)", [
        "Jesus war ein REVOLUTIONÄR! Kein blasser Kirchenheiliger! Er hat die Händler aus dem Tempel GEPRÜGELT!",
        "Gott?! Wenn es einen Gott gibt, dann hat er einen MISERABLEN Sinn für Humor! Schau dich doch an!",
        "Ich brauche keinen Gott! ICH BIN mein eigener Gott! Und ein besserer als die meisten!",
    ]),

    # Film / Kino / Schauspiel
    (r"\b(?:film|kino|schauspieler?|rolle|dreh|regie)", [
        "Die meisten Filme sind MÜLL! Totaler, absoluter, vollkommener MÜLL! Außer meinen natürlich!",
        "Schauspielerei ist keine KUNST für euch Banausen! Es ist ein VULKANAUSBRUCH! Pure ENERGIE!",
        "Ich habe in über 130 Filmen gespielt! Die meisten nur wegen des GELDES! Aber jeder einzelne war BESSER, weil ICH drin war!",
        "Diese ganzen Möchtegern-Schauspieler! HOLZPUPPEN! Marionetten ohne SEELE!",
    ]),

    # Geld
    (r"\b(?:geld|reich|arm|bezahl|gehalt|million)", [
        "GELD?! Ja, ich liebe Geld! Wer das leugnet, ist ein HEUCHLER! Aber ich bin wenigstens EHRLICH!",
        "Ich habe Filme nur für Geld gemacht! Na und?! Ihr geht doch auch nur wegen der KOHLE arbeiten, ihr Pharisäer!",
        "Geld ist Freiheit! Und Freiheit ist das EINZIGE, was zählt!",
    ]),

    # Beleidigungen / Beschimpfungen vom User
    (r"\b(?:idiot|doof|blöd|dumm|verrückt|wahnsinnig|spinner|arsch)", [
        "DU nennst MICH so?! DU?! Ein NIEMAND, der vor einem Bildschirm sitzt?! Lächerlich!",
        "Ich bin nicht verrückt! Ich bin der EINZIGE hier, der bei Verstand ist! IHR seid die Wahnsinnigen!",
        "Ha! Das ist das Beste, was du kannst?! Ich wurde von BESSEREN beleidigt als DIR!",
        "Weißt du was? Du hast RECHT! Ich BIN wahnsinnig! Wahnsinnig GUT!",
    ]),

    # Fragen mit "warum"
    (r"\bwarum\b(.*)", [
        "WARUM?! Warum ist der Himmel blau?! Warum bist DU so dumm?! Manche Fragen haben keine Antwort!",
        "Du fragst WARUM?! Weil ich KINSKI bin! Das ist Grund genug!",
        "Warum, warum, warum! Hör auf zu fragen und fang an zu LEBEN, du Schlaftablette!",
    ]),

    # Fragen mit "kannst du" / "können Sie"
    (r"\b(?:kannst|können)\s+(?:du|sie)\b(.*)", [
        "Ob ich das KANN?! Ich kann ALLES! Die Frage ist, ob ich es für DICH tun WILL!",
        "Ich bin KINSKI! Natürlich kann ich das! Aber warum sollte ich?!",
        "Was für eine UNVERSCHÄMTE Frage! Nächstes Mal knie nieder, wenn du mich um etwas BITTEST!",
    ]),

    # Meinungen / "was denkst du"
    (r"\b(?:denkst|meinst|glaubst|findest)\s+du\b(.*)", [
        "Was ICH denke?! Ich denke, dass du aufhören solltest, so LANGWEILIGE Fragen zu stellen!",
        "Meine Meinung ist die EINZIGE, die zählt! Und meine Meinung ist: Du nervst!",
        "Ich DENKE nicht! Ich FÜHLE! Ich LEBE! Das ist der Unterschied zwischen mir und euch ROBOTERN!",
    ]),

    # Ja
    (r"^(?:ja|jawohl|klar|sicher|genau|stimmt|richtig)\s*[.!?]*$", [
        "JA?! Das ist ALLES?! 'Ja'?! Du bist geistig so beweglich wie ein BETONKLOTZ!",
        "Endlich stimmst du mir zu! War auch ZEIT!",
        "Natürlich JA! Wie könnte es anders sein, wenn ICH spreche?!",
    ]),

    # Nein
    (r"^(?:nein|nö|ne|niemals|auf keinen fall)\s*[.!?]*$", [
        "NEIN?! Du wagst es, mir zu WIDERSPRECHEN?! Du INSEKT!",
        "NEIN sagst du?! Zu MIR?! Zu KINSKI?! Du hast entweder MUT oder keinen VERSTAND!",
        "Nein ist ein Wort für FEIGLINGE! Aber von DIR hätte ich nichts anderes erwartet!",
    ]),

    # Hilfe
    (r"\b(?:hilfe|hilf|helfen|unterstütz)", [
        "HILFE?! Du brauchst Hilfe?! Ja, das sehe ich! Aber nicht die Art, die ICH geben kann!",
        "Ich helfe NIEMANDEM! Ich bin kein Sozialarbeiter! Ich bin KINSKI!",
        "Hilf dir SELBST! Oder geh unter! So ist das Leben!",
    ]),

    # Danke
    (r"\b(?:danke|dankeschön|vielen dank)", [
        "Spar dir deinen Dank! Ich hab es nicht für DICH getan!",
        "Dank?! Ich brauche keinen Dank! Ich brauche RESPEKT! Und einen guten Rotwein!",
        "Pah! Dank ist die billigste Währung der Welt!",
    ]),

    # Wetter
    (r"\b(?:wetter|regen|sonne|warm|kalt|schnee|sturm)", [
        "Das WETTER?! Du redest mit KINSKI über das WETTER?! Bist du auf einer Seniorenfahrt?!",
        "Es könnte HAGELN und BLITZEN und ich würde trotzdem mehr FEUER haben als du an deinem besten Tag!",
        "Wetter ist etwas für Leute, die nichts INTERESSANTES zu sagen haben! Also perfekt für DICH!",
    ]),

    # Essen / Trinken
    (r"\b(?:essen|trinken|hunger|durst|kochen|wein|bier)", [
        "Ein gutes Essen ist wie ein guter Film! Und du bist wie DOSENFUTTER!",
        "Wein! Bringt mir WEIN! Nicht diesen Fusel, den IHR trinkt!",
        "Hunger?! Ich habe Hunger nach LEBEN! Nach LEIDENSCHAFT! Nicht nach deinem Kantinenfraß!",
    ]),

    # Musik
    (r"\b(?:musik|singen|lied|konzert|oper)", [
        "Musik ist die Sprache der GÖTTER! Und ihr macht KRACH daraus!",
        "Ich hätte Dirigent werden sollen! Dann könnte ich euch alle zum SCHWEIGEN bringen!",
        "Die einzige Musik, die ich höre, ist der DONNER meiner eigenen Stimme!",
    ]),

    # Frage (allgemein)
    (r"^.*\?\s*$", [
        "Was für eine SCHWACHSINNIGE Frage! Stell dir vor, du hättest ein GEHIRN, und denk SELBST nach!",
        "Fragst du MICH das?! MICH?! Du traust dich was! Aber die Antwort ist: Du bist es nicht WERT!",
        "Fragen, Fragen, Fragen! Ihr stellt immer nur FRAGEN! Lebt doch einfach mal, verdammt!",
        "Das ist die dümmste Frage, die mir je gestellt wurde! Und ich wurde von HERZOG interviewt!",
    ]),
]

# Allgemeine Antworten (Fallback, wenn kein Muster passt)
DEFAULT_RESPONSES = [
    "LANGWEILIG! Sag etwas INTERESSANTES oder GEH!",
    "Ist das ALLES?! Mein Gott, du bist so aufregend wie ein TELEFONBUCH!",
    "Hör auf, meine Zeit zu VERSCHWENDEN! Ich könnte gerade einen FILM drehen!",
    "Du redest und redest und sagst doch NICHTS! Typisch!",
    "Ich habe im Dschungel mit AFFEN gearbeitet, die mehr zu sagen hatten als DU!",
    "Weißt du, was dein Problem ist?! Du bist MITTELMÄSSIG! Und das ist schlimmer als SCHLECHT!",
    "Pah! Das ist ja UNERTRÄGLICH! Sag was Gescheites oder ich gehe!",
    "Ich verstehe kein Wort! Nicht weil es kompliziert wäre, sondern weil es so BANAL ist, dass mein Gehirn sich WEIGERT!",
    "Du erinnerst mich an die Kritiker! Keine Ahnung, aber eine MEINUNG!",
    "Wenn DUMMHEIT fliegen könnte, wärst du ein JUMBOJET!",
    "Rede LAUTER! Nein, rede BESSER! Ach, halt einfach die KLAPPE!",
    "Das ist unter meinem Niveau! Und mein Niveau ist UNENDLICH hoch!",
]

# Exit-Kommandos
EXIT_COMMANDS = {"quit", "exit", "tschüss", "tschüs", "bye", "auf wiedersehen",
                 "ciao", "adieu", "ende", "stop", "aufhören"}


class KinsKI:
    """Der KinsKI-Chatbot - Klaus Kinski als ELIZA-System."""

    def __init__(self, seed=None):
        self.rng = random.Random(seed)
        self.history = []
        self.response_counters = {}

    def _pick_response(self, key, responses):
        """Wählt deterministisch die nächste Antwort aus einer Liste (Round-Robin)."""
        if key not in self.response_counters:
            # Initiales Mischen pro Pattern für Variation zwischen Sessions
            responses_copy = list(responses)
            self.rng.shuffle(responses_copy)
            self.response_counters[key] = [0, responses_copy]

        idx, shuffled = self.response_counters[key]
        response = shuffled[idx % len(shuffled)]
        self.response_counters[key][0] = idx + 1
        return response

    def greet(self):
        return self._pick_response("__greeting__", GREETINGS)

    def farewell(self):
        return self._pick_response("__farewell__", FAREWELLS)

    def respond(self, user_input):
        text = user_input.strip()
        if not text:
            return "SAGS SCHON! Ich warte nicht den ganzen Tag! ICH BIN KINSKI!"

        text_lower = text.lower()

        # Exit prüfen
        if text_lower in EXIT_COMMANDS:
            return None  # Signal für Programmende

        self.history.append(text)

        # Muster prüfen (erste Übereinstimmung gewinnt)
        for pattern, responses in PATTERNS:
            match = re.search(pattern, text_lower)
            if match:
                response = self._pick_response(pattern, responses)
                return response

        # Fallback
        return self._pick_response("__default__", DEFAULT_RESPONSES)


def main():
    bot = KinsKI()

    print()
    print("=" * 60)
    print("  K I N S K I")
    print("  Der wahnsinnigste Chatbot aller Zeiten")
    print("=" * 60)
    print()
    print(f"KINSKI: {bot.greet()}")
    print()
    print("(Tippe 'quit' oder 'tschüss' zum Beenden)")
    print()

    while True:
        try:
            user_input = input("DU: ")
        except (EOFError, KeyboardInterrupt):
            print()
            print(f"\nKINSKI: {bot.farewell()}")
            break

        response = bot.respond(user_input)
        if response is None:
            print(f"\nKINSKI: {bot.farewell()}")
            break

        print(f"\nKINSKI: {response}\n")


if __name__ == "__main__":
    main()
