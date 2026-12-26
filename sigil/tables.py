from fontTools.otlLib.builder import buildCoverage
from fontTools.ttLib.tables import otTables


class SharedCoverage(otTables.Coverage):
    written = None

    def preWrite(self, font):
        if self.written is None:
            self.written = super().preWrite(font), self.Format
        table, self.Format = self.written
        return dict(table)


def add_lookups(font, glyphs, rules):
    table = font["GSUB"].table
    first_change = len(table.LookupList.Lookup)
    first_sweep = first_change + len(rules.changes)
    mark_groups = add_mark_groups(font, glyphs)
    writer = LookupWriter(font.getReverseGlyphMap(), mark_groups, first_change)
    added = [writer.change(change) for change in rules.changes]
    added += [writer.sweep(sweep) for sweep in rules.sweeps]
    table.LookupList.Lookup.extend(added)
    table.LookupList.LookupCount = len(table.LookupList.Lookup)
    return [first_sweep + index for index in range(len(rules.sweeps))]


def add_mark_groups(font, glyphs):
    names = sorted(glyphs.marks)
    sets = existing_mark_groups(font["GDEF"].table)
    first = len(sets.Coverage)
    glyph_ids = font.getReverseGlyphMap()
    sets.Coverage += [buildCoverage(glyphs.marks[name], glyph_ids) for name in names]
    sets.MarkSetCount = len(sets.Coverage)
    return {name: index for index, name in enumerate(names, start=first)}


def existing_mark_groups(table):
    table.Version = 0x00010002
    if getattr(table, "MarkGlyphSetsDef", None) is None:
        table.MarkGlyphSetsDef = otTables.MarkGlyphSetsDef()
        table.MarkGlyphSetsDef.MarkSetTableFormat = 1
        table.MarkGlyphSetsDef.Coverage = []
    return table.MarkGlyphSetsDef


class LookupWriter:
    def __init__(self, glyph_ids, mark_groups, first_change):
        self.glyph_ids = glyph_ids
        self.mark_groups = mark_groups
        self.first_change = first_change
        self.known = {}

    def change(self, change):
        if change.kind == "swap":
            return lookup([extension(1, single(change.mapping))])
        return lookup([extension(2, multiple(change.mapping))])

    def sweep(self, sweep):
        if sweep.backward:
            tables = [extension(8, self.backward(item)) for item in sweep.rules]
        else:
            tables = [extension(6, self.forward(item)) for item in sweep.rules]
        return lookup(tables, sweep.view.flag, self.mark_groups.get(sweep.view.mark_group))

    def coverages(self, sets):
        return [self.coverage(frozenset(names)) for names in sets]

    def coverage(self, names):
        if names not in self.known:
            shared = SharedCoverage()
            shared.glyphs = sorted(names, key=self.glyph_ids.__getitem__)
            self.known[names] = shared
        return self.known[names]

    def forward(self, item):
        table = otTables.ChainContextSubst()
        table.Format = 3
        table.BacktrackCoverage = self.coverages(reversed(item.before))
        table.InputCoverage = self.coverages(item.target)
        table.LookAheadCoverage = self.coverages(item.after)
        last_first = sorted(item.actions.items(), reverse=True)
        table.SubstLookupRecord = [self.record(index, change) for index, change in last_first]
        table.BacktrackGlyphCount = len(item.before)
        table.InputGlyphCount = len(item.target)
        table.LookAheadGlyphCount = len(item.after)
        table.SubstCount = len(item.actions)
        return table

    def record(self, index, change):
        record = otTables.SubstLookupRecord()
        record.SequenceIndex = index
        record.LookupListIndex = self.first_change + change
        return record

    def backward(self, item):
        table = otTables.ReverseChainSingleSubst()
        table.Format = 1
        table.Coverage = self.coverages(item.target)[0]
        table.BacktrackCoverage = self.coverages(reversed(item.before))
        table.LookAheadCoverage = self.coverages(item.after)
        table.Substitute = [item.actions[name] for name in table.Coverage.glyphs]
        table.BacktrackGlyphCount = len(item.before)
        table.LookAheadGlyphCount = len(item.after)
        table.GlyphCount = len(table.Substitute)
        return table


def single(mapping):
    table = otTables.SingleSubst()
    table.mapping = dict(mapping)
    return table


def multiple(mapping):
    table = otTables.MultipleSubst()
    table.mapping = {name: list(parts) for name, parts in mapping.items()}
    return table


def extension(lookup_type, table):
    wrapper = otTables.ExtensionSubst()
    wrapper.Format = 1
    wrapper.ExtensionLookupType = lookup_type
    wrapper.ExtSubTable = table
    return wrapper


def lookup(tables, flag=0, mark_group=None):
    made = otTables.Lookup()
    made.LookupType = 7
    made.LookupFlag = flag
    made.SubTable = tables
    made.SubTableCount = len(tables)
    if mark_group is not None:
        made.MarkFilteringSet = mark_group
    return made


def add_features(font, lookups_by_tag, labels):
    table = font["GSUB"].table
    records = table.FeatureList.FeatureRecord
    before = list(records)
    added = [feature_record(font, tag, ids, labels) for tag, ids in lookups_by_tag.items()]
    ordered = sorted([*before, *added], key=lambda record: record.FeatureTag)
    table.FeatureList.FeatureRecord = ordered
    table.FeatureList.FeatureCount = len(ordered)
    positions = {id(record): index for index, record in enumerate(ordered)}
    for language in language_systems(table):
        kept = [positions[id(before[index])] for index in language.FeatureIndex]
        language.FeatureIndex = sorted([*kept, *(positions[id(record)] for record in added)])
        language.FeatureCount = len(language.FeatureIndex)


def feature_record(font, tag, lookup_ids, labels):
    record = otTables.FeatureRecord()
    record.FeatureTag = tag
    record.Feature = otTables.Feature()
    record.Feature.LookupListIndex = sorted(lookup_ids)
    record.Feature.LookupCount = len(lookup_ids)
    record.Feature.FeatureParams = feature_label(font, labels[tag]) if tag in labels else None
    return record


def feature_label(font, text):
    label = otTables.FeatureParamsStylisticSet()
    label.Version = 0
    label.UINameID = font["name"].addMultilingualName({"en": text}, mac=False)
    return label


def language_systems(table):
    for record in table.ScriptList.ScriptRecord:
        script = record.Script
        yield from filter(None, [script.DefaultLangSys])
        yield from (item.LangSys for item in script.LangSysRecord)
