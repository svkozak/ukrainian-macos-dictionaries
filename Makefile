# Ukrainian dictionaries for macOS Dictionary.app
#   make sources   download fresh source data into ./src
#   make           build both dictionaries (needs Apple's Dictionary Development Kit)
#   make install   copy them to ~/Library/Dictionaries
#   make dist      pack the release files into ./dist
#   make release   sources + build + dist + GitHub release (needs gh)
VERSION ?= $(shell date +%Y.%m.%d)
DDK     ?= $(HOME)/Applications/Dictionary Development Kit
SUB      = VERSION=$(VERSION) DDK="$(DDK)"
PKG      = dist/stage/UkrainianDictionaries

.PHONY: all sources install dist release clean
all:
	$(MAKE) -C uk-thesaurus $(SUB)
	$(MAKE) -C uk-wikt $(SUB)

sources:
	sh scripts/fetch_sources.sh

install:
	$(MAKE) -C uk-thesaurus install
	$(MAKE) -C uk-wikt install

dist:
	rm -rf dist
	mkdir -p $(PKG)
	ditto uk-thesaurus/build/objects/UkrainianThesaurus.dictionary $(PKG)/UkrainianThesaurus.dictionary
	ditto uk-wikt/build/objects/UkrainianWiktionary.dictionary $(PKG)/UkrainianWiktionary.dictionary
	cp LICENSE-DICTIONARIES.md COPYING src/SOURCES.txt $(PKG)/
	cd dist/stage && ditto -c -k --norsrc --noextattr --keepParent UkrainianDictionaries ../UkrainianDictionaries.zip
	gzip -9c uk-thesaurus/build/UkrainianThesaurus.xml > dist/UkrainianThesaurus.xml.gz
	gzip -9c uk-wikt/build/UkrainianWiktionary.xml > dist/UkrainianWiktionary.xml.gz
	rm -rf dist/stage
	ls -lh dist

release: sources all dist
	gh release create v$(VERSION) dist/* --title "Словники $(VERSION)" --notes-file src/SOURCES.txt

clean:
	$(MAKE) -C uk-thesaurus clean
	$(MAKE) -C uk-wikt clean
	rm -rf dist
