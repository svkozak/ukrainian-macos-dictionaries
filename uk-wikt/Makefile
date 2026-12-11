# Build & install the Ukrainian Wiktionary dictionary for macOS Dictionary.app
DICT_NAME   = UkrainianWiktionary
SRC        ?= ../src
VERSION    ?= $(shell date +%Y.%m.%d)
DDK        ?= $(HOME)/Applications/Dictionary Development Kit
DEST        = $(HOME)/Library/Dictionaries

all: build/$(DICT_NAME).xml
	sed "s/@VERSION@/$(VERSION)/" $(DICT_NAME).plist > build/$(DICT_NAME).plist
	cd build && "$(DDK)/bin/build_dict.sh" -v 10.11 $(DICT_NAME) $(DICT_NAME).xml ../$(DICT_NAME).css $(DICT_NAME).plist

build/$(DICT_NAME).xml: wiktdict.py $(SRC)/ukwiktionary.xml.bz2 $(SRC)/uk_forms.txt $(SRC)/kaikki-Ukrainian.jsonl
	python3 -I wiktdict.py $(SRC)/ukwiktionary.xml.bz2 $(SRC)/uk_forms.txt build $(SRC)/kaikki-Ukrainian.jsonl

install:
	rm -rf "$(DEST)/$(DICT_NAME).dictionary"
	ditto build/objects/$(DICT_NAME).dictionary "$(DEST)/$(DICT_NAME).dictionary"
	touch "$(DEST)"
	@echo "Installed. Restart Dictionary.app and enable it in Settings."

clean:
	rm -rf build
