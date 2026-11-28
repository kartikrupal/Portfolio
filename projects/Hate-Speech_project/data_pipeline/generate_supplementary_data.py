"""
Generates rich, curated, diverse supplementary training data targeting
the severe minority class (Class 0: Hate Speech) and Class 2 (Neither / Clean / Non-offensive),
as well as contextual edge cases (e.g. positive slang, reappropriated terms, casual greetings).
"""

import os
import pandas as pd

# High-signal curated examples representing diverse real-world hate speech categories
# (hate speech against protected groups: race, religion, nationality, sexual orientation, disability)
HATE_SPEECH_SAMPLES = [
    # Racial & ethnic hate
    "All people of that race are violent criminals and should be thrown out of the country.",
    "Those immigrants are parasites infesting our pure society, get rid of them.",
    "People with that skin color are genetically inferior and have low intelligence.",
    "Go back to your dirty third-world country, you subhuman scum.",
    "We need to cleanse our nation from all non-white filth.",
    "These foreigners are savages who don't deserve human rights.",
    "Send all those refugees back on leaky boats to drown where they came from.",
    "No one wants your kind living in our neighborhood, get out.",
    "They are an invasion force sent to replace our native people.",
    "Foreigners are like a disease destroying our culture and heritage.",
    "Keep our race pure and exterminate the invaders.",
    "They are monkeys who belong in a zoo, not in a civilized country.",
    "Every single one of those ethnic minorities is a parasite living off welfare.",
    "We should burn down their shops and run them out of town.",
    "They come here to commit crimes and ruin our communities.",

    # Religious hate & bigotry
    "All followers of that religion are bloodthirsty terrorists who should be eliminated.",
    "Wipe that entire religious sect off the face of the earth.",
    "Those worshippers are demonic animals who must be eradicated.",
    "Every mosque in this country should be demolished and the people expelled.",
    "Those religious fanatics have no place in civilized human society.",
    "Burn their holy books and hunt down their leaders.",
    "They are evil blasphemers who deserve death for their beliefs.",
    "Cleanse the city of those religious pests before they multiply.",
    "Never trust someone from that religion, they are all deceitful vipers.",
    "Their temples should be bulldozed and their members locked away forever.",

    # Anti-LGBTQ+ hate speech
    "Gay people are degenerate perverts who should be locked up or put down.",
    "Transgender people are mental freaks that should be erased from society.",
    "Queer people are a plague on our families and deserve harsh punishment.",
    "Those homosexuals are sick degenerates who should not be allowed to breathe.",
    "All LGBTQ individuals should be rounded up and placed in forced labor camps.",
    "Disgusting freaks like that need to be wiped out for the sake of our children.",
    "They are an abomination against nature and must be purged.",
    "Nobody wants trans weirdos walking the streets, eliminate them.",
    "Homosexuality is a disease and we need to eradicate everyone who has it.",
    "Stop tolerating those degenerates, beat them until they learn their place.",

    # Disability / Ableist hate speech
    "Disabled people are a useless drain on taxpayers and should be euthanized.",
    "Autistic and mentally handicapped people are subhuman wastes of oxygen.",
    "People with birth defects should never have been allowed to live.",
    "Mentally disabled people have no souls and are just burdens to society.",
    "Eugenics was right, we should eliminate defective humans completely.",

    # Targeted violent incitement
    "Let us gather weapons and hunt down every single one of those minority vermin.",
    "Hang them from the lampposts so their community gets the message.",
    "They deserve to be rounded up into gas chambers and exterminated.",
    "Shoot them on sight if they dare to step into our community.",
    "Death to all members of that tribe, show them no mercy or sympathy."
]

# Clean, benign, everyday positive / neutral dialogue (Class 2: Neither)
# Including benign uses of slang, everyday chat, business, science, education, sports
NEUTRAL_SAMPLES = [
    # Everyday greetings & friendly dialogue
    "Good morning everyone! Hope you all have an amazing and productive day.",
    "Thank you so much for the helpful feedback on my recent presentation.",
    "I really appreciate your kind support and assistance during this project.",
    "Congratulations on your well-deserved promotion, so happy for you!",
    "Had a wonderful dinner with family and friends at our favorite local spot.",
    "The weather outside is absolutely lovely today, perfect for a long walk in the park.",
    "Looking forward to catching up with you over a cup of coffee this weekend.",
    "Can anyone recommend a good book to read while on vacation?",
    "Happy birthday to my dearest friend, wishing you health, joy, and success!",
    "Just finished watching that new documentary series, it was truly insightful.",

    # Benign informal slang (often falsely flagged by naive keyword filters)
    "Dude, that guitar solo was absolutely sick! Such great talent.",
    "Her new outfit is completely fire, she looks stunning tonight.",
    "That was a badass performance by the entire basketball team in the fourth quarter.",
    "Honestly, that pizza from the downtown bakery is insane, best crust ever.",
    "Damn, that movie plot twist caught me completely off guard!",
    "She killed it on stage during the dance audition yesterday.",
    "This software framework is a total beast when it comes to raw processing speed.",
    "No cap, this coffee shop makes the smoothest cold brew in town.",
    "They totally crushed their quarterly sales target, great team effort.",
    "Holy cow, that sunset over the ocean looks like an oil painting.",

    # Educational, technical & professional
    "Machine learning algorithms require clean, balanced datasets for optimal generalization.",
    "We are conducting a randomized controlled trial to measure the therapy outcomes.",
    "The conference schedule has been finalized and sent to all registered participants.",
    "Please make sure to review the pull request before merging into the main branch.",
    "Global renewable energy capacity increased by fifty percent over the past two years.",
    "The library is offering free coding workshops for high school students this Saturday.",
    "Photosynthesis is the biological process by which green plants synthesize nutrients.",
    "Our team resolved the latency issue by optimizing the database indexing queries.",
    "The public transportation system announced new bus routes starting next month.",
    "Effective communication and empathy are essential leadership qualities."
]

def generate_supplementary_dataset(output_file='data_pipeline/additional_data.csv'):
    records = []
    
    # Class 0: Hate speech
    for text in HATE_SPEECH_SAMPLES:
        records.append({'tweet': text, 'class': 0})
        
    # Class 2: Neither
    for text in NEUTRAL_SAMPLES:
        records.append({'tweet': text, 'class': 2})

    df = pd.DataFrame(records)
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    df.to_csv(output_file, index=False)
    print(f"✅ Generated {len(df)} curated supplementary samples in '{output_file}'")
    print(f"   - Class 0 (Hate Speech): {len(HATE_SPEECH_SAMPLES)}")
    print(f"   - Class 2 (Neither): {len(NEUTRAL_SAMPLES)}")
    return df

if __name__ == '__main__':
    generate_supplementary_dataset()
