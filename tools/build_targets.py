"""Build the NL/DE target list: markdown + CSV.

Data comes from three public member lists (KNSV, ESA, Fachverband der
Gewuerzindustrie) and from each company's own contact page.
Run: python tools/build_targets.py
"""

from __future__ import annotations

import csv
import pathlib

# tier, name, country, city, focus, email, website, person, note
ROWS = [
    # ---------------- Tier 1: co-founder candidates, owner-run SMEs ----------------
    ("1", "Royal Polak Spices", "NL", "Steenwijk", "Cinnamon and spice import, blending", "info@royalpolakspices.com", "royalpolakspices.com", "", "Family firm, B2B cinnamon focus"),
    ("1", "Spicemasters", "NL", "Harderwijk", "Spice import, grinding, steam treatment, packing", "info@spicemasters.nl", "spicemasters.nl", "", "Own processing, mid-size"),
    ("1", "Arva Specerijen", "NL", "Wijhe", "Herb and spice trade, milling, blending, packing", "info@arva.nl", "arva.nl", "", "Owner-run"),
    ("1", "Korf Food Products", "NL", "Voorthuizen", "Spice, seed and herb import, processing, distribution", "info@kfp.nl", "kfp.nl", "", "Importer and processor"),
    ("1", "Hottentot Spices", "NL", "Maarssen", "Herb, spice and dehydrated vegetable import", "info@hottentotspices.com", "hottentotspices.com", "", "Family name is known in Dutch spice trade"),
    ("1", "VNK B.V.", "NL", "Biddinghuizen", "Growing, drying, cutting and trading herbs and spices", "info@vnk-herbs.nl", "vnk-herbs.nl", "", "Grower and trader"),
    ("1", "HVS International", "NL", "Lelystad", "Sourcing and distribution of culinary herbs and spices", "info@hvsint.com", "hvsint.com", "", "Sourcing desk"),
    ("1", "Lenersan Poortman", "NL", "Dordrecht", "Stockholding importer of spices, seeds, dried fruit", "info@lenersanpoortman.com", "lenersanpoortman.com", "", "Own warehouse, part of Group Depre"),
    ("1", "Van der Does Spice Brokers", "NL", "Dordrecht", "Spice brokerage, audits, traceability", "info@doesspice.com", "doesspice.com", "", "Broker: talks about traceability already"),
    ("1", "De Monchy Natural Products", "NL", "Rotterdam", "Direct sourcing, quality control, distribution of spices and vanilla", "info@monchynp.com", "monchynaturalproducts.com", "", "Origin sourcing"),
    ("1", "Organic Flavour Company", "NL", "Veenendaal", "Organic tea, herb and spice import, blending, private label", "info@ofc.nl", "ofc.nl", "", "Organic only"),
    ("1", "Natural Spices", "NL", "Mijdrecht", "Herb and spice production, private label", "klantenservice@naturalspices.nl", "naturalspices.com", "", "Producer and wholesaler"),
    ("1", "Arasco Food", "NL", "Haarlem", "Trading and sourcing of spices, cocoa, nuts, seeds", "aras@arascofood.com", "arascofood.com", "", "Trader"),
    ("1", "Pepperdesk", "NL", "Breda", "Pepper and spice import, sourcing desk", "traffic@pepperdesk.com", "pepperdesk.com", "", "Linked to Spice Route Sourcing"),
    ("1", "Toget-R", "NL", "Heerhugowaard", "Trade agent for spices, coffee, cashew, coconut, rice", "Rietje@Toget-R.com", "toget-r.com", "", "Agent, one person"),
    ("1", "Unispices Wazaran", "NL", "Hoofddorp", "Indonesian spice processing and export", "info@unispiceswazaran.com", "unispiceswazaran.com", "", "Own plants in Indonesia"),
    ("1", "Vanille", "NL", "Breda", "Vanilla import straight from origin", "info@vanille.nl", "vanille.nl", "", "Single-origin importer"),
    ("1", "Dutch Organics", "NL", "Vlissingen", "Organic raw materials, herbs and spices", "info@dutchorganics.nl", "dutchorganics.nl", "", "KNSV lists it as Dutch Organic Company"),
    ("1", "Dani Food Ingredients", "NL", "Nijkerk", "Organic herbs, spices, seeds sourcing", "teameurope@danifoods.com", "danifoodingredients.com", "", "Warehouse in Rotterdam"),
    ("1", "Epos Specerijen", "NL", "Nijkerk", "Herbs, spices, marinades, sauces", "info@epos-specerijen.nl", "epos-specerijen.nl", "", "Part of Bieze Food Group"),
    ("1", "De Weerd Specerijen", "NL", "Steenwijk", "Blending herbs and spices, taste development", "info@deweerd.nl", "deweerd.nl", "", "Blender"),
    ("1", "Van Beekum Specerijen", "NL", "Harderwijk", "Herb and spice wholesale, blending, webshop", "klantenservice@vanbeekumspecerijen.nl", "vanbeekumspecerijen.nl", "", "Wholesaler and producer"),
    ("1", "Kutas Europe", "NL", "Rotterdam", "Mediterranean herb and spice processing", "info@kutas.com.tr", "kutas.com.tr", "", "Turkish group; NL office publishes no own address"),
    ("1", "Willy Arnold GmbH", "DE", "Barsbuettel", "Spice and herb trade near Hamburg", "info@willyarnold.de", "willy-arnold.de", "", "Owner-run trader"),
    ("1", "Husarich GmbH", "DE", "Hamburg", "Spice import and processing, Indian turmeric", "info@husarich.com", "husarich.com", "Jessica Scheffer, Jan Kahlweiss", "Two managing directors, on the Impressum"),
    ("1", "Stamer GmbH", "DE", "Hamburg", "Spice and herb trading house", "office@stamer.biz", "stamer.biz", "Sven Stamer", "Owner and CEO, on the Impressum"),
    ("1", "Kraeuter Mix GmbH", "DE", "Abtswind", "Herbs and spices, drying, cutting, blending", "info@kraeuter-mix.de", "kraeuter-mix.de", "Christoph Mix, Bernhard Mix, Marco Grasmeder", "Family owners, on the Impressum"),
    ("1", "Lay Gewuerze GmbH", "DE", "Grabfeld", "Spice processing", "info@lay-gewuerze.de", "lay-gewuerze.de", "", "SME"),
    ("1", "Mina Gewuerze", "DE", "Feldkirchen", "Spice trade and processing", "m.oezdemir@mina-gewuerze.de", "mina-gewuerze.de", "M. Oezdemir", "One published address, likely the owner"),
    ("1", "Krakau und Soehne Gewuerze", "DE", "Dorsten", "Spice processing", "mail@krakau-gewuerze.de", "krakau-gewuerze.de", "", "Family firm"),
    ("1", "Gewuerzmuehle Hartkorn", "DE", "Muelheim-Kaerlich", "Spice milling", "info@hartkorn-gewuerze.de", "hartkorn-gewuerze.de", "", "SME"),
    ("1", "Gustav Ehlert GmbH", "DE", "Verl", "Spice and seasoning production", "info@ehlert-gmbh.de", "ehlert-gmbh.de", "", "SME"),
    ("1", "Nubassa Gewuerzwerk", "DE", "Viernheim", "Spice processing", "info@nubassa.de", "nubassa.de", "", "SME"),
    ("1", "Schulze Schuco-Gewuerze", "DE", "Nuernberg", "Spice processing", "schuco@schuco-gewuerze.de", "schuco-gewuerze.de", "", "SME"),
    ("1", "Waldheimer Gewuerze", "DE", "Waldheim", "Spice processing", "kontakte@waldheimer-gewuerze.de", "waldheimer-gewuerze.de", "", "SME"),

    # ---------------- Tier 2: problem interviews, bigger houses and labs ----------------
    ("2", "Nedspice EMEA", "NL", "Rotterdam", "Spice sourcing, sterilising, grinding, packing", "spices@nedspice.com", "nedspice.com", "Jorien van Gulick, MD from Feb 2026", "Group CEO Alfons van Gulick"),
    ("2", "Catz International", "NL", "Rotterdam", "Spice, coconut, nut and dried fruit trading house", "tropical@catz.nl", "catz.nl", "Albert Berisa, MD", "Name on catz.nl people page"),
    ("2", "Verstegen Spices and Sauces", "NL", "Rotterdam", "Spice blends for retail and industry", "info@verstegen.nl", "verstegen.nl", "Mark Schraauwen, CEO; Michel Driessen, owner", "CEO change reported on their site"),
    ("2", "Koninklijke Euroma", "NL", "Zwolle", "Herb and spice flavour solutions", "info@euroma.com", "euroma.com", "Mathys Boeren, CEO", "Name on their news page"),
    ("2", "BCFoods Europe", "NL", "Purmerend", "Spice, herb and dehydrated vegetable import", "", "bcfoodseurope.com", "", "No general mailbox; named staff on contact page"),
    ("2", "AVS Spice Brokers", "NL", "Rotterdam", "Spice brokerage", "info@avsspice.com", "avsspice.com", "", "No name published on site"),
    ("2", "Tradin Organic", "NL", "Amsterdam", "Organic ingredient sourcing, turmeric", "contact form only", "tradinorganic.com", "Floris Wesseling, CEO", "Name on their news page"),
    ("2", "Olam food ingredients (ofi)", "NL", "Amsterdam", "Global spice and ingredient supply", "contact form only", "ofi.com", "Prakash Jhanwer, MD Spices", "Group level name only"),
    ("2", "C. Steinweg-Handelsveem", "NL", "Rotterdam", "Storage, handling and forwarding", "info@nl.steinweg.com", "steinweg.com", "", "Warehouse operator, sees every lot"),
    ("2", "CTCS Europe", "NL", "Venray", "Herb, spice and dehydrated vegetable trade", "info@ctcs.de", "ctcs.de", "", "German-run, Dutch site"),
    ("2", "Mulder Marne", "NL", "Biddinghuizen", "Cleaning, grinding, packing of seeds and spice seeds", "info@muldermarne.nl", "muldermarne.nl", "", "Processing"),
    ("2", "P. de Vrij Moerkapelle", "NL", "Moerkapelle", "Storage, cleaning, sterilisation, packing", "info@devrijgroup.com", "devrijmoerkapelle.nl", "", "Group address"),
    ("2", "Food Ingredients Service Center Europe", "NL", "Etten-Leur", "Heat treatment of spices, herbs, seeds", "info@rr-ve.com", "fisce.eu", "", "Now Red River van Eck, Acomos group"),
    ("2", "Solina Nederland", "NL", "Rotterdam", "Seasonings, sauces, spice solutions", "contact form only", "nl.solina.com", "", ""),
    ("2", "Trianon Spices", "NL", "Schiedam", "Pepper, cinnamon, clove, ginger processing", "contact form only", "trianonspices.com", "", "Factory in Tanzania"),

    # Tier 2 labs: they see the failures first
    ("2", "QTI Services", "NL", "Rotterdam", "Food and feed testing, inspection", "qti@qti-services.com", "qti-services.com", "", "Lab"),
    ("2", "TLR International Laboratories", "NL", "Ridderkerk", "Chemical, microbiological and DNA analysis", "contact@tlr.nl", "tlr-international.com", "", "Lab"),
    ("2", "Nofalab (Cotecna)", "NL", "Schiedam", "Sampling and testing", "customerservice@nofalab.nl", "nofalab.com", "", "Lab, now Cotecna"),
    ("2", "Agrolab Dr. Verwey", "NL", "Barendrecht", "Food, feed and spice testing", "info@drverwey.nl", "agrolab.com", "", "Lab"),
    ("2", "SGS Nederland", "NL", "Spijkenisse", "Testing, inspection, certification", "contact form only", "sgs.nl", "", "Large body, slow to answer"),
    ("2", "De Vrij Quality Solutions", "NL", "Moerkapelle", "Validated steam decontamination of spices", "info@devrijqualitysolutions.nl", "devrijqualitysolutions.nl", "", "Treatment, not chemistry"),
    ("2", "High Quality Organics", "NL", "Weesp", "Organic herb and spice import, blending, co-packing", "contact form only", "hqorganics.com", "", "US parent"),
    ("2", "Fuchs GmbH (Fuchs Gruppe)", "DE", "Dissen", "Spice processing, retail brands", "info@fuchs.de", "fuchsgruppe.com", "Nils Meyer-Pries, Marco Winkhold", "Board names on the Impressum"),
    ("2", "Worlee NaturProdukte", "DE", "Hamburg", "Botanical and fruit raw materials", "naturprodukte@worlee.de", "worlee.de", "Stefan Koch, Christian Missfeld", "MDs on the Impressum"),
    ("2", "Plant Lipids Europe", "DE", "Stuhr", "Spice and herb extracts", "info@plantlipids.com", "plantlipids.com", "", "European entity publishes no names"),
    ("2", "Synthite Industries", "DE", "Bremen", "Oleoresins and spice extracts", "contact form only", "synthite.com", "", "Indian group, European office"),
    ("2", "Henry Lamotte Oils", "DE", "Bremen", "Botanical oils and raw materials", "info@lamotte-oils.de", "lamotte-oils.de", "", ""),
    ("2", "RAPS GmbH", "DE", "Kulmbach", "Spice and seasoning blends", "info@raps.com", "raps.de", "", ""),
    ("2", "Moguntia Food Group", "DE", "Georgsmarienhuette", "Spice and seasoning blends", "moguntia@moguntia.com", "moguntia.com", "", ""),
    ("2", "VAN HEES GmbH", "DE", "Walluf", "Spice and ingredient solutions", "info@van-hees.com", "van-hees.com", "", ""),
    ("2", "Pacovis food solutions", "DE", "Sassenberg", "Spice and ingredient blends", "info@pacovis-food.de", "pacovis-food.de", "", ""),
    ("2", "Hamburger Gewuerz-Muehle", "DE", "Hamburg", "Spice milling and trade", "info@hgmspice.de", "hgmspice.de", "", "Hamburg house"),
    ("2", "HANSEATA Theofil Zuther", "DE", "Hamburg", "Spice trade", "info@hanseata-hamburg.de", "hanseata-hamburg.de", "", "Hamburg house"),
    ("2", "Harms Food", "DE", "Hamburg", "Food raw materials trade", "harmsfood@harmsfood.de", "harmsfood.com", "", ""),
    ("2", "Luzius und Stuehff", "DE", "Hamburg", "Spice trade", "info@luzius-stuehff.de", "luzius-stuehff.com", "", ""),
    ("2", "Schwab GmbH", "DE", "Hamburg", "Spice trade", "contact form only", "schwabgmbh.de", "", "No Impressum reachable"),
    ("2", "Brueckner-Werke", "DE", "Hamburg", "Spice and food processing", "bruecknerwerke@bwhh.de", "brueckner-werke.de", "", ""),
    ("2", "Kraeutertempel", "DE", "Hamburg", "Herb and spice trade", "info@kraeutertempel.de", "kraeutertempel.de", "", ""),
    ("2", "Lindner Gebr.", "DE", "Hamburg", "Spice processing", "info@lindner-gebr.de", "lindner-gebr.de", "", ""),
    ("2", "EXTRAKTA Strauss", "DE", "Norderstedt", "Spice extracts", "info@extrakta.de", "extrakta.de", "", ""),
    ("2", "J.H. Luettge (proderna)", "DE", "Norderstedt", "Spice and food raw materials", "info@proderna.de", "proderna.de", "", ""),
    ("2", "Gusto GmbH", "DE", "Bremerhaven", "Spice and food processing", "info@gusto-bhv.de", "gusto-bhv.de", "", "Check address before sending"),
    ("2", "Poppe und Groninger", "DE", "Seevetal", "Spice trade", "info@pogro.de", "pogro.de", "", ""),
    ("2", "Mueggenburg Pflanzliche Rohstoffe", "DE", "Bad Bramstedt", "Plant raw materials", "info@mueggenburg.com", "mueggenburg.com", "", ""),
    ("2", "Gewuerzmuehle Brecht", "DE", "Eggenstein", "Spice milling", "info@gewuerzmuehle-brecht.de", "gewuerzmuehle-brecht.de", "", ""),
    ("2", "Ed. Brinkmann Gewuerzmuehle", "DE", "Koeln", "Spice milling", "info@gewuerzmuehle-brinkmann.eu", "", "", ""),
    ("2", "Kahler Gewuerze", "DE", "Berlin", "Spice processing", "info@kahler-berlin.de", "kahler-berlin.de", "", ""),
    ("2", "Uyar Europe", "DE", "Berlin", "Spice trade, Turkish group", "info@uyarspice.com", "uyarspice.com", "", ""),
    ("2", "AKO GmbH", "DE", "Ronnenberg", "Spice processing", "info@ako-gewuerze.de", "ako-spice.com", "", ""),
    ("2", "HAGESUED Interspice", "DE", "Hemmingen", "Spice processing", "info@hagesued.de", "hagesued.de", "", ""),
    ("2", "Scheid AG", "DE", "Ueberherrn", "Spice processing", "info@scheid-gewuerze.de", "scheid-gewuerze.de", "", ""),
    ("2", "Riske Ingredients", "DE", "Saarlouis", "Spice and ingredients", "info@riske-ingredients.de", "riske-ingredients.de", "", ""),
    ("2", "Rosemarie Eppers", "DE", "Saarbruecken", "Spice processing", "info@eppers-gewuerze.de", "eppers-gewuerze.de", "", ""),
    ("2", "Tro-Kost", "DE", "Sandhausen", "Spice and food raw materials", "info@tro-kost.de", "tro-kost.de", "", ""),
    ("2", "Ph. Seyfried Gewuerzmuehle", "DE", "Mannheim", "Spice milling", "info@seyma.de", "seyma.de", "", ""),
    ("2", "Gustav Essig / Insula", "DE", "Mannheim", "Spice and baking ingredients", "info@insula-essig.de", "insula-essig.de", "", ""),
    ("2", "Diafood GmbH", "DE", "Heidelberg", "Food ingredients", "info@diafood.de", "diafood.de", "", ""),
    ("2", "ARONA GmbH", "DE", "Waibstadt", "Spice and food processing", "info@arona.de", "arona.de", "", ""),
    ("2", "Kraeutermuehle GmbH", "DE", "Koelleda", "Herb milling", "rechnung@kraeutermuehle.de", "kraeutermuehle.de", "", "Billing address only"),
    ("2", "KUNDIG Nahrungsmittel", "DE", "Ritschenhausen", "Spice and ingredient processing", "info.de@kuendig.com", "kuendig.com", "", ""),
    ("2", "BIOSTERIL", "DE", "Ritschenhausen", "Sterilisation of spices and herbs", "info@biosteril.de", "biosteril.de", "", "Treatment house"),
    ("2", "Hallesche Essig- und Senffabrik", "DE", "Bad Duerrenberg", "Spice and vinegar", "info@hes-gewuerze.de", "hes-gewuerze.de", "", ""),
    ("2", "Merschbrock-Wiese", "DE", "Rietberg", "Spice processing", "info@gewuerze.com", "gewuerze.com", "", ""),
    ("2", "AVO-Werke August Beisse", "DE", "Belm", "Spice and seasoning", "info@avo.de", "avo.de", "", ""),
    ("2", "DAGEMA eG", "DE", "Willich", "Spice processing", "info@dagema.com", "dagema.com", "", ""),
    ("2", "Beck Gewuerze und Additive", "DE", "Schnaittach", "Spice and additives", "info@beck-gewuerze.de", "beck-gewuerze.de", "", ""),
    ("2", "Kirchner Gewuerze", "DE", "Baunach", "Spice processing", "info@kirchner-gewuerze.de", "kirchner-gewuerze.de", "", ""),
    ("2", "KKS Karl Konrad", "DE", "Kirchheimbolanden", "Spice and taste", "info@kks-geschmack.de", "kks-geschmack.de", "", ""),
    ("2", "R. Noethen (ronco-safran)", "DE", "Huerth", "Saffron and spices", "kontakt@ronco-safran.de", "ronco-safran.de", "", "Saffron is a fraud-prone product"),
    ("2", "Gebr. Neeb (Nebona)", "DE", "Graefelfing", "Spice processing", "info@nebona-gewuerze.de", "nebona-gewuerze.de", "", ""),
    ("2", "NovaTaste Production", "DE", "Freilassing", "Spice and seasoning", "office@novataste.com", "novataste.com", "", ""),
    ("2", "Reinert Gruppe", "DE", "Erftstadt", "Food solutions", "info@reinert-gruppe.de", "reinert-gruppe.de", "", ""),
    ("2", "Saatenberg Handels", "DE", "Baden-Baden", "Seed and raw material trade", "office@saatenberg.com", "saatenberg.com", "", ""),
    ("2", "aga SAAT", "DE", "Neukirchen-Vluyn", "Seed and spice raw materials", "info@agasaat.de", "agasaat.de", "", ""),
    ("2", "Erhard Schiele", "DE", "Hamlar", "Herbs and fruit", "erhard.schiele@web.de", "", "", "Small, private address style"),
    ("2", "Steinicke Haus der Hochlandgewuerze", "DE", "Luechow-Seerau", "Mountain spices", "r.steinicke@steinicke-gmbh.de", "steinicke-gmbh.de", "", "Owner address"),
    ("2", "Max Food", "DE", "Grabfeld", "Spice and food", "info@maxfood.de", "maxfood.de", "", ""),
    ("2", "Vision Food", "DE", "Grabfeld", "Spice and food", "contact form only", "visionfood.de", "", ""),
    ("2", "Cochstedter Gewuerzpflanzen", "DE", "Hecklingen", "Regional spice plants", "cochstedter-gewuerzpflanzen@t-online.de", "", "", "Grower cooperative"),
    ("2", "MAWEA Majoranwerk", "DE", "Aschersleben", "Marjoram and herbs", "info@majoranwerk.de", "majoranwerk.de", "", ""),
    ("2", "ESG Kraeuter", "DE", "Asbach-Baeumenheim", "Herbs", "sales@esg-kraeuter.de", "esg-kraeuter.de", "", ""),
    ("2", "Kroll Fine Food (florapharm)", "DE", "Schesslitz", "Herbs and tea", "info@florapharm.de", "florapharm.de", "", ""),
    ("2", "Meat Cracks Technologie", "DE", "Muehlen", "Spice technology", "info@meatcracks.de", "meatcracks.de", "", ""),
    ("2", "UMA FOOD TECHNOLOGY", "DE", "Meeder", "Food technology", "info@uma-food.com", "uma-food.com", "", ""),
    ("2", "Voelpel GmbH", "DE", "Koenigsmoos", "Spice processing", "info@voelpel.net", "voelpel.net", "", ""),
    ("2", "Ulrich Walter (Lebensbaum)", "DE", "Diepholz", "Organic herbs and spices", "info@lebensbaum.de", "lebensbaum.de", "", "Organic brand"),
    ("2", "Bell Flavors und Fragrances", "DE", "Leipzig", "Flavours and spice blends", "info@bell-europe.com", "bell-europe.com", "", ""),
    ("2", "Griffith Foods", "DE", "Muenster", "Seasonings and coatings", "contact form only", "griffithfoods.com", "", ""),
    ("2", "Huegli Nahrungsmittel", "DE", "Radolfzell", "Seasonings and food", "huegli@huegli.de", "huegli.de", "", ""),
    ("2", "Belkern GmbH", "DE", "Frankfurt", "Food raw materials", "mail@belkern.com", "belkern.com", "", ""),
    ("2", "Groco Food", "DE", "Greven", "Food raw materials", "info@groco.de", "groco-food.de", "", ""),
    ("2", "EDORA Gewuerze", "DE", "Kleinostheim", "Spice processing", "info@edora.net", "edora.net", "", ""),
    ("2", "HELA Gewuerzwerk", "DE", "Ahrensburg", "Spice and seasoning", "info@hela.eu", "hela.eu", "", ""),
    ("2", "Terheggen und Dethlefsen", "DE", "Hamburg", "Food engineering", "info@terheggen-dethlefsen.de", "terheggen-dethlefsen.de", "", ""),
    ("2", "Greiwing logistics", "DE", "Hamburg", "Logistics", "info@greiwing.de", "greiwing.de", "", "Sees every container"),

    # ---------------- Tier 3: adjacent builders ----------------
    ("3", "Open Food Chain", "NL", "Amsterdam", "Traceability records into a scannable product passport", "contact form only", "openfoodchain.com", "Marieke de Ruyter de Wildt", "Peer talk"),
    ("3", "Meridia", "NL", "Amsterdam", "Field-data checks, risk assessment for agri supply chains", "contact form only", "meridia.land", "Thomas Vaassen, Simon Ulvund", "Peer talk"),
    ("3", "CIED", "NL", "Netherlands", "Farm-to-fork traceability with certificate data", "contact form only", "cied.eu", "Akash Mathew, Sudeesh Narayanan, Anto Varghese", "Peer talk"),
    ("3", "Fairfood / Trace", "NL", "Netherlands", "Farm to consumer records, part of Solidaridad", "contact form only", "fairfood.org", "", "Impact organisation"),
    ("3", "Florigen", "NL", "Netherlands", "Botanical ingredients with analytical validation", "contact form only", "florigen.nl", "Rudi Dieleman, Jurien Koster", "Botanical supply"),
    ("3", "OURZ", "DE", "Germany", "Batch due diligence, supplier mapping, EUDR workflows", "contact form only", "ourz.world", "Antoni Hauptmann", "Closest to your method"),
    ("3", "Polygon One", "DE", "Duesseldorf", "EUDR compliance software, plot checks, TRACES", "contact form only", "polygon-one.com", "Niklas Glienke, Alexander Ruetjes, Yannik Hampe", "Closest on compliance"),
    ("3", "Tracifier", "DE", "Hamburg", "Supply-chain records with certificate checks", "contact form only", "tracifier.com", "Jako Kordi", "Hamburg, same city as spice trade"),

    # ---------------- Tier 4: places to be seen ----------------
    ("4", "YES!Delft Meet your co-founder", "NL", "Delft / Rotterdam", "Free matching evening, hardware bias", "", "yesdelft.com/services/meet-your-co-founder", "", "Book the next session"),
    ("4", "findyourcofounder.nl", "NL", "Netherlands", "Founder index, no algorithm", "", "findyourcofounder.nl", "", "Post the profile this week"),
    ("4", "YC Co-Founder Matching", "US / global", "Online", "Matching by skills and location filter", "", "ycombinator.com/cofounder-matching", "", "Free, agtech tag exists"),
    ("4", "Gruenderplattform", "DE", "Germany", "State-backed co-founder tool", "", "gruenderplattform.de/unternehmen-gruenden/co-founder", "", "German text ready in the profile file"),
    ("4", "SIBB Co-Founder Matching", "DE", "Berlin", "Monthly evening, small ticket", "", "sibb.de", "", ""),
    ("4", "Antler Continental Europe", "DE / NL", "Berlin, Amsterdam, Munich", "Cohort with a solo-founder matching track", "", "antler.co/continental-europe", "", "Full-time and travel"),
    ("4", "StartLife", "NL", "Wageningen", "Agrifood accelerator, zero equity", "", "startlife.nl/accelerate", "", "Needs two founders"),
    ("4", "F and A Next", "NL", "Wageningen", "Investor summit, 19-20 May 2027", "", "fanext.com", "", "One room, many buyers"),
    ("4", "Fi Europe", "DE", "Frankfurt", "Ingredient fair, 17-19 Nov 2026", "", "figlobal.com/fieurope", "", "Bring the phone and the brief"),
    ("4", "BIOFACH", "DE", "Nuernberg", "Organic fair, 10-13 Feb 2026", "", "biofach.de", "", ""),
    ("4", "Kitchen Republic", "NL", "Netherlands", "Food founder community", "", "kitchenrepublic.nl/en/community", "", ""),
    ("4", "EIT Food FoodHIVE", "EU", "Online", "Food system startup network", "", "eitfoodhive.eu", "", ""),
    ("4", "Growth Alliance", "DE", "Germany", "Agrifood startup ecosystem", "", "growthalliance.de", "", ""),
    ("4", "FSIWS Weihenstephan", "DE", "Freising", "Food startup incubator with a co-founder board", "", "fsiws.com/fsiws-community", "", ""),
]


def esc(text: str) -> str:
    return text.replace("|", "/")


def md_table(rows) -> str:
    head = (
        "| # | Name | City | What they do | Public contact | Person published |\n"
        "|---|---|---|---|---|---|\n"
    )
    lines = []
    for i, (tier, name, country, city, focus, email, site, person, note) in enumerate(rows, 1):
        contact = email
        if site:
            contact = (contact + " · " + site) if contact else site
        place = city + (", " + country if country else "")
        lines.append(
            f"| {i} | **{esc(name)}** | {esc(place)} | {esc(focus)} | {esc(contact)} | {esc(person)} |"
        )
    return head + "\n".join(lines) + "\n"


def main() -> int:
    rows = [r for r in ROWS if r[1]]
    by_tier = {t: [r for r in rows if r[0] == t] for t in "1234"}

    head = f"""# Target list: Netherlands and Germany

**PROPOSAL** · built 14 Dec 2026 · Manohar MN · Invictus-Core

## What this is

{len(rows)} rows. Every name comes from a public list or a company page: the KNSV
member list, the European Spice Association member list, the Fachverband der
Gewuerzindustrie member list, and each company's own contact page.

The machine file is `docs/target_list_nl_de_v1.csv`. Load it in a sheet, fill the
`date_written` and `reply` columns, and keep it as the record of the search.

## Read the tiers before you write

- **Tier 1: {len(by_tier["1"])} owner-run houses.** This is the co-founder pool. One
  owner or two, a real trade, a person who decides alone. Write to these first.
- **Tier 2: {len(by_tier["2"])} houses, labs and processors.** These are interviews.
  They will not join you. They will tell you how a hold works and name other people.
- **Tier 3: {len(by_tier["3"])} builders.** Peers. Ask where the build breaks.
- **Tier 4: {len(by_tier["4"])} places to be seen.** Events, matching tools, fairs.

## Before you send anything

1. Check that the person still works there. Names come from Impressum and news pages.
2. Write to a person, not a mailbox, where a name is published.
3. One message, one question, one ask. Twenty minutes is the ask.
4. The words to use are in `docs/COFOUNDER_PROFILES_v1.md`.

---

## Tier 1: co-founder candidates

"""
    parts = [head, md_table(by_tier["1"])]
    parts.append("""

## Tier 2: interviews, buyers and labs

""" + md_table(by_tier["2"]))
    parts.append("""

## Tier 3: builders in the same field

""" + md_table(by_tier["3"]))
    parts.append("""

## Tier 4: places to be seen

""" + md_table(by_tier["4"]))
    parts.append("""
---

## Order of work

**Week 1.** Ten Tier 1 houses in the Netherlands. Use the Dutch first paragraph.
**Week 2.** Ten Tier 1 houses in Germany. Use the German first paragraph.
**Week 3.** Four Tier 2 labs and two forwarders. They see the failures first.
**Week 4.** Three Tier 3 builders. Then pick the one person you would work with for
a year.

## Limits

- I did not rank companies by turmeric volume. No public ranking exists. The order
  inside a tier follows the source list, not a promise.
- I did not check that a business trades spices today. The association lists prove
  membership, nothing more.
- Some addresses are group or billing addresses. The note column in the CSV says so
  where I saw it.
- I could not find a current name for BCFoods Europe, AVS Spice and Schwab. Write to
  the general contact there.
- Every address is one the company publishes itself. Use it for one message, and
  stop if they do not answer.

**Footer.** Invictus-Core · Manohar MN · Bengaluru, India. Internal file.
""")

    md = "".join(parts)
    pathlib.Path("docs/TARGET_LIST_NL_DE_v1.md").write_text(md, encoding="utf-8")

    with open("docs/target_list_nl_de_v1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(
            ["tier", "name", "country", "city", "focus", "public_email",
             "website", "person_published", "note", "date_written", "reply"]
        )
        for r in rows:
            w.writerow(list(r) + ["", ""])

    print(f"rows: {len(rows)}")
    for t in "1234":
        print(f"tier {t}: {len(by_tier[t])}")
    print("wrote docs/TARGET_LIST_NL_DE_v1.md and docs/target_list_nl_de_v1.csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
