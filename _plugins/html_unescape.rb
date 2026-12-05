# frozen_string_literal: true

require "cgi"

# `html_unescape` Liquid filter: turns HTML codes (&amp;, &#38;, &#x2014;, &mdash;, &nbsp;, ...)
# back into characters. strip_html removes tags but leaves these codes behind, and front-matter
# descriptions can contain them too. Used by _includes/plain-text.html.
module HtmlUnescapeFilter
  # Named codes CGI.unescapeHTML doesn't know (it handles &amp; &lt; &gt; &quot; &apos; and all
  # numeric codes). Plus a few common ones that show up in prose.
  NAMED = {
    "nbsp" => " ", "mdash" => "—", "ndash" => "–", "hellip" => "…",
    "lsquo" => "‘", "rsquo" => "’", "ldquo" => "“", "rdquo" => "”",
    "laquo" => "«", "raquo" => "»", "middot" => "·", "copy" => "©", "eacute" => "é",
  }.freeze

  def html_unescape(input)
    text = CGI.unescapeHTML(input.to_s)
    text.gsub(/&([a-z]+);/i) { NAMED.fetch(Regexp.last_match(1).downcase, Regexp.last_match(0)) }
  end
end

Liquid::Template.register_filter(HtmlUnescapeFilter)
