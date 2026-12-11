# Build & install the Ukrainian thesaurus for macOS Dictionary.app
# Usage: make SRC=/path/to/sources DDK="/path/to/Dictionary Development Kit"
DICT_NAME   = UkrainianThesaurus
SRC        ?= ../src
VERSION    ?= $(shell date +%Y.%m.%d)
DDK        ?= $(HOME)/Applications/Dictionary Development Kit
DEST        = $(HOME)/Library/Dictionaries

all: build/$(DICT_NAME).xml
	sed "s/@VERSION@/$(VERSION)/" $(DICT_NAME).plist > build/$(DICT_NAME).plist
	cd build && "$(DDK)/bin/build_dict.sh" -v 10.11 $(DICT_NAME) $(DICT_NAME).xml ../$(DICT_NAME).css $(DICT_NAME).plist

build/$(DICT_NAME).xml: gen.py build/wikt_syn.json $(SRC)/th_uk_UA.dat $(SRC)/uk_forms.txt
	python3 -I gen.py $(SRC)/th_uk_UA.dat $(SRC)/uk_forms.txt build build/wikt_syn.json

build/wikt_syn.json: wikt_syn.py $(SRC)/ukwiktionary.xml.bz2 $(SRC)/kaikki-Ukrainian.jsonl
	mkdir -p build && python3 -I wikt_syn.py $(SRC)/ukwiktionary.xml.bz2 $(SRC)/kaikki-Ukrainian.jsonl $@

install:
	rm -rf "$(DEST)/$(DICT_NAME).dictionary"
	ditto build/objects/$(DICT_NAME).dictionary "$(DEST)/$(DICT_NAME).dictionary"
	touch "$(DEST)"
	@echo "Installed. Restart Dictionary.app and enable it in Settings."

clean:
	rm -rf build
