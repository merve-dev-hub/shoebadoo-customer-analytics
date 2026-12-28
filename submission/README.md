# Feature Design und Auswahl

Neben den klassischen RFM-Features (Recency, Frequency und Monetary) wurden drei zusätzliche Features entwickelt, um das Kaufverhalten der Kunden differenzierter abzubilden.

**Return Rate:** Misst den Anteil der retournierten Bestellungen an allen Bestellungen eines Kunden. Im Schuhhandel ist dieses Feature besonders relevant, da beispielsweise Passformprobleme oder abweichende Produktwahrnehmungen das Retourenverhalten beeinflussen können. Eine erhöhte Retourenquote kann zudem Auswirkungen auf den tatsächlichen Kundenwert haben.  
**Online Share:** Beschreibt den Anteil der Online-Bestellungen an allen Bestellungen eines Kunden. Das Feature ermöglicht eine Unterscheidung zwischen überwiegend online und stationär einkaufenden Kunden und schafft eine Grundlage für eine gezieltere Omnichannel-CRM-Steuerung.  
**Purchase Interval CV:** Misst die relative Schwankung der zeitlichen Abstände zwischen den Bestellungen eines Kunden. Dadurch lässt sich erkennen, ob Kunden regelmäßig oder eher unregelmäßig einkaufen. Veränderungen in der Kaufregelmäßigkeit können Hinweise auf ein verändertes Kundenverhalten und ein mögliches Abwanderungsrisiko liefern.

# Zeitkonsistenz und Leakage Prevention

Alle Features werden für zwei definierte Stichtage (30.06.2024 und 31.12.2024) berechnet. Als Beobachtungszeitraum dient jeweils ein rollierendes 12-Monats-Fenster.

Um Data Leakage zu vermeiden, werden ausschließlich Informationen berücksichtigt, die zum jeweiligen Stichtag bereits verfügbar waren. Kundenregistrierungen, Bestellungen und Retouren werden anhand ihrer jeweiligen Datumsfelder entsprechend gefiltert.

Zukünftige Bestellungen oder Retouren fließen somit nicht rückwirkend in die Feature-Berechnung ein. Kunden ohne Kaufhistorie bleiben im Datensatz erhalten. Features, die mangels ausreichender Kaufhistorie nicht berechnet werden können, werden als fehlende Werte gekennzeichnet.

# Maschinenlesbares Feature Manifest

Das feature_manifest.json wurde bewusst in einem strukturierten, maschinenlesbaren JSON-Format erstellt. Dadurch können die Feature-Definitionen nicht nur von Entwicklern, sondern auch automatisiert von anderen Systemen verarbeitet werden.

Mögliche KI-Tools zur Verarbeitung und Analyse des Manifests sind:

    ChatGPT
    Claude
    Gemini
    GitHub Copilot

Das Manifest ermöglicht es neuen Teammitgliedern, die fachlichen und technischen Entscheidungen hinter jedem Feature schnell nachzuvollziehen.

# Pipeline und Feature-Logik

Die Feature-Berechnung wurde modular in Python umgesetzt. Dabei wird zwischen der Transformation der Rohdaten und der eigentlichen Feature-Berechnung unterschieden.

Die Funktion transform_raw_data() übernimmt die grundlegende Aufbereitung der Datensätze, beispielsweise die Konvertierung der Datumsfelder und die Entfernung identischer Duplikate.

Die Funktionen calculate_rfm() und calculate_additional_features() berechnen die jeweiligen Customer Features. Beide Funktionen verwenden einen frei definierbaren Parameter as_of_date.

Über die zentrale Funktion run_pipeline(as_of_date) können sämtliche Features für einen beliebigen Stichtag erzeugt werden. Dadurch lassen sich neue Snapshots ohne Anpassung der eigentlichen Berechnungslogik erstellen.

Die Umsetzung erfolgt bewusst ohne zusätzliches Feature-Store-Framework, um die Lösung übersichtlich und wartbar zu halten.

# Kundensegmentierung

Für die Kundensegmentierung wurde ein regelbasierter Ansatz gewählt. Die Entscheidung dafür basiert auf der guten Interpretierbarkeit und der direkten Nutzbarkeit für CRM-Maßnahmen.

Die Kunden werden anhand ihrer letzten Kaufaktivität (Recency) und ihrer Bestellfrequenz (Frequency) in sechs Segmente eingeteilt:

**Champions:** Aktive Kunden mit mindestens fünf Bestellungen und einem letzten Kauf innerhalb der letzten 60 Tage.  
**Loyal:** Aktive Kunden mit mindestens zwei Bestellungen und einem letzten Kauf innerhalb der letzten 90 Tage.  
**At Risk:** Kunden, deren letzter Kauf zwischen 91 und 180 Tagen zurückliegt.  
**Lost:** Kunden, deren letzter Kauf mehr als 180 Tage zurückliegt.  
**New / Occasional:** Kunden mit aktueller Kaufaktivität, aber weniger als zwei Bestellungen innerhalb des Beobachtungszeitraums. 
**New / No Purchase:** Kunden ohne bisher beobachtete gültige Bestellung.  

Die Segmentierung erfolgt zum Stichtag 31.12.2024. Die Schwellenwerte wurden zunächst fachlich festgelegt und dienen als explorative Grundlage für die CRM-Steuerung.

Anschließend werden die Segmente hinsichtlich Kundenanzahl, Umsatz, durchschnittlicher Retourenquote und Bestellfrequenz verglichen.

Die Segmentierung ermöglicht eine gezieltere Kundenansprache. Während Champions durch exklusive Angebote gebunden werden können, bieten insbesondere At-Risk-Kunden Potenzial für gezielte Reaktivierungskampagnen.

# Identifikation von Churn-Signalen

Zur Identifikation möglicher Abwanderungssignale wurden die Customer Features zum Stichtag 31.12.2024 deskriptiv zwischen den Kundensegmenten verglichen.

Dabei zeigen insbesondere Recency und Frequency deutliche Unterschiede zwischen den Segmenten.

At-Risk-Kunden weisen durchschnittlich 129 Tage seit ihrem letzten Kauf auf. Bei Champions sind es lediglich rund 26 Tage. Auch die Bestellfrequenz unterscheidet sich deutlich: Champions tätigen durchschnittlich 6,93 Bestellungen, während Lost-Kunden nur auf 1,19 Bestellungen kommen.

Monetary liefert eine zusätzliche wirtschaftliche Perspektive. At-Risk-Kunden haben im Beobachtungszeitraum durchschnittlich 888,86 € Umsatz generiert. Dadurch stellen sie ein interessantes Zielsegment für Reaktivierungskampagnen dar.

Die Retourenquote und der Online-Anteil unterscheiden sich zwischen den Segmenten dagegen nur geringfügig. Der Purchase Interval CV liefert ergänzende Informationen zum Kaufverhalten, zeigt jedoch kein eindeutiges Muster hinsichtlich des Abwanderungsrisikos.

Insgesamt erscheinen Recency und Frequency als die wichtigsten operativen Indikatoren. Monetary hilft zusätzlich bei der Priorisierung von Reaktivierungsmaßnahmen.

Die Ergebnisse sind als deskriptive Zusammenhänge zu verstehen. Eine tatsächliche Prognosegüte wurde nicht untersucht, da kein separates Churn-Modell trainiert wurde.

# Kanalanalyse

Für die Kanalanalyse wurden die ursprünglichen Akquisitionskanäle der Kunden mit ihrem tatsächlichen Kaufverhalten verglichen.

Die durchschnittlichen Umsätze unterscheiden sich zwischen den Akquisitionskanälen nur geringfügig. Referral-Kunden erzielen mit 955,47 € den höchsten durchschnittlichen Umsatz, während Organic-Kunden mit 926,01 € den niedrigsten Wert aufweisen.

Auch die durchschnittliche Bestellfrequenz und Retourenquote sind über alle Akquisitionskanäle hinweg relativ ähnlich. Ein eindeutiger Vorteil eines bestimmten Akquisitionskanals lässt sich anhand dieser Daten daher nicht feststellen.

Bei der Betrachtung der tatsächlichen Kaufkanäle zeigt sich, dass rund 69 % der Bestellungen online erfolgen. Stationäre Bestellungen weisen mit durchschnittlich 296,60 € jedoch einen höheren Bestellwert auf als Online-Bestellungen mit 277,69 €.

Für die CRM-Steuerung ergeben sich daraus mehrere Ansatzpunkte: Referral- und Paid-Social-Kunden können hinsichtlich ihrer langfristigen Wertentwicklung genauer untersucht werden. Darüber hinaus bietet das unterschiedliche Bestellwertniveau Potenzial für kanalübergreifende Marketingmaßnahmen.

Insgesamt zeigen die Ergebnisse, dass der ursprüngliche Akquisitionskanal allein keine ausreichende Grundlage für die Bewertung des Kundenwerts darstellt. Das tatsächliche Kaufverhalten sollte stärker in die CRM-Segmentierung einbezogen werden.