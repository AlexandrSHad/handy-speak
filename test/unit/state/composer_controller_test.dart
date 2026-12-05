import 'package:flutter_test/flutter_test.dart';
import 'package:handy_speak/state/composer_controller.dart';

// ComposerController unit tests — pure controller logic (no binding, no
// services, no widget tree): dual sentence/math buffers, activeIndex/caret
// branching, and the math mutators. The cross-controller "setLanguage clears
// the sentence" behaviour lives in language_controller_test.dart.

void main() {
  group('ComposerController · dual buffers', () {
    test('Keyboard and Symbols share one (sentence) buffer', () {
      final c = ComposerController();
      c.addChar('h');
      c.addChar('i');
      expect(c.text, 'hi');

      c.setMode(InputMode.symbols);
      c.appendWord('help');
      expect(c.text, 'hi help');
      expect(c.tokens, ['hi', 'help']);

      c.setMode(InputMode.keyboard);
      expect(c.text, 'hi help'); // same buffer
    });

    test('Math is a separate buffer; switching is non-destructive', () {
      final c = ComposerController();
      c.addChar('h');
      c.addChar('i');

      c.setMode(InputMode.math);
      expect(c.text, ''); // math starts empty
      c.appendMathDigit('3');
      c.appendMathOp('+');
      c.appendMathDigit('4');

      // Switch away and back — math problem preserved.
      c.setMode(InputMode.keyboard);
      expect(c.text, 'hi'); // sentence intact
      c.setMode(InputMode.math);
      expect(c.text.trim(), '3 + 4'); // math remembered
    });

    test('clear() clears the active buffer only', () {
      final c = ComposerController();
      c.addChar('h');
      c.setMode(InputMode.math);
      c.appendMathDigit('9');

      c.clear(); // active = math
      expect(c.text, '');

      c.setMode(InputMode.keyboard);
      expect(c.text, 'h'); // sentence survived
    });

    test('clearSentence() wipes the sentence but leaves math intact', () {
      final c = ComposerController();
      c.addChar('h');
      c.setMode(InputMode.math);
      c.appendMathDigit('9');

      c.clearSentence();
      c.setMode(InputMode.keyboard);
      expect(c.text, '');
      c.setMode(InputMode.math);
      expect(c.text.trim(), '9');
    });

    test('clearSentence() is a no-op when already empty (no notify spam)', () {
      final c = ComposerController();
      var notifications = 0;
      c.addListener(() => notifications++);

      c.clearSentence();
      expect(notifications, 0);
    });
  });

  group('ComposerController · activeIndex', () {
    test('keyboard: trailing in-progress token shows the caret', () {
      final c = ComposerController();
      c.addChar('h');
      c.addChar('i');
      expect(c.activeIndex, 0); // one token, no trailing space
    });

    test('keyboard: -1 once a space ends the word', () {
      final c = ComposerController();
      c.addChar('h');
      c.addChar('i');
      c.addChar(' '); // a trailing space ends the in-progress word
      expect(c.activeIndex, -1);
    });

    test('math: trailing in-progress number shows the caret', () {
      final c = ComposerController();
      c.setMode(InputMode.math);
      c.appendMathDigit('4');
      c.appendMathDigit('2');
      expect(c.tokens, ['42']);
      expect(c.activeIndex, 0);
    });

    test('math: -1 after an operator (trailing space)', () {
      final c = ComposerController();
      c.setMode(InputMode.math);
      c.appendMathDigit('3');
      c.appendMathOp('+');
      expect(c.activeIndex, -1); // ends with space
    });

    test('symbols: no caret (not a typing mode)', () {
      final c = ComposerController();
      c.setMode(InputMode.symbols);
      c.appendWord('help');
      expect(c.activeIndex, -1);
    });
  });

  group('ComposerController · loadText', () {
    test('keyboard: a loaded phrase is padded and replaces the message', () {
      final c = ComposerController();
      c.addChar('z');
      c.loadText('I need help');
      // The pre-typed z is gone — replace stays (OQ6). The buffer ends in
      // exactly one trailing space: the last word is a completed tile.
      expect(c.text, 'I need help ');
      expect(c.tokens, ['I', 'need', 'help']);
      expect(c.activeIndex, -1);
      // The event carries the phrase as passed (OQ2b), never the pad.
      expect(c.lastEvent, isA<TextLoaded>());
      expect((c.lastEvent! as TextLoaded).text, 'I need help');
    });

    test('keyboard: trailing whitespace normalizes; empty stays empty', () {
      final c = ComposerController();
      c.loadText('abc ');
      expect(c.text, 'abc '); // exactly one space, never two
      c.loadText('');
      expect(c.text, '');
      c.loadText('   ');
      expect(c.text, ''); // whitespace-only loads as an empty buffer
    });

    test('keyboard: the next keystroke starts a new word', () {
      final c = ComposerController();
      c.loadText('I need help');
      c.addChar('x');
      expect(c.text, 'I need help x');
      expect(c.tokens, ['I', 'need', 'help', 'x']);
      expect(c.activeIndex, 3);
    });

    test('keyboard: the first backspace removes the virtual space', () {
      final c = ComposerController();
      c.loadText('I need help');
      c.backspace();
      expect(c.text, 'I need help');
      // The caret word is back, like typed-space-then-backspace today.
      expect(c.activeIndex, 2);
    });

    test('symbols: padded too, and the tile survives a switch to keyboard',
        () {
      final c = ComposerController();
      c.setMode(InputMode.symbols);
      c.loadText('I need help');
      expect(c.text, 'I need help '); // the shared sentence buffer
      expect(c.activeIndex, -1);
      c.setMode(InputMode.keyboard);
      expect(c.activeIndex, -1); // the last word stays a tile
    });

    test('math: stores verbatim — no pad, no normalization', () {
      final c = ComposerController();
      c.setMode(InputMode.math);
      c.loadText('I need help');
      expect(c.text, 'I need help');
      expect(c.tokens, ['I', 'need', 'help']);
      expect(c.activeIndex, 2); // today's in-progress caret word stays
      // OQ2b holds in math too: the event carries the phrase as passed.
      expect(c.lastEvent, isA<TextLoaded>());
      expect((c.lastEvent! as TextLoaded).text, 'I need help');
      // The phrase's own trailing whitespace rides along, un-normalized.
      c.loadText('abc ');
      expect(c.text, 'abc ');
    });

    test('math: mutators keep their current outcomes on the unpadded buffer',
        () {
      final c = ComposerController();
      c.setMode(InputMode.math);
      c.loadText('I need help');
      c.appendMathDigit('5');
      expect(c.text, 'I need help 5'); // space-delimited last-resort branch

      c.loadText('I am 6');
      c.appendMathDigit('2');
      expect(c.text, 'I am 62'); // gluing onto a trailing number

      c.loadText('I need help');
      c.mathBackspace();
      expect(c.text, 'I need hel'); // a real glyph on the first press
    });
  });

  group('ComposerController · math mutators', () {
    test('appendMathDigit groups; appendMathOp tiles; backspace undoes', () {
      final c = ComposerController();
      c.setMode(InputMode.math);

      c.appendMathDigit('4');
      c.appendMathDigit('2');
      expect(c.text, '42');

      c.appendMathOp('×');
      expect(c.text, '42 × ');

      c.appendMathDigit('5');
      expect(c.text, '42 × 5');

      c.mathBackspace();
      expect(c.text, '42 ×');

      c.mathBackspace();
      expect(c.text, '42');
    });

    test('math mutators never touch the sentence buffer', () {
      final c = ComposerController();
      c.addChar('h'); // sentence

      c.setMode(InputMode.math);
      c.appendMathDigit('1');
      c.appendMathOp('+');
      c.mathBackspace();

      c.setMode(InputMode.keyboard);
      expect(c.text, 'h'); // untouched
    });

    test('mathBackspace is a no-op on empty (no notify)', () {
      final c = ComposerController();
      c.setMode(InputMode.math);
      var notifications = 0;
      c.addListener(() => notifications++);
      c.mathBackspace();
      expect(notifications, 0);
    });
  });
}
