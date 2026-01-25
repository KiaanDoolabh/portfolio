############################################################
#
# Author: Kiaan Doolabh
# Course: CS3363 - Programming Languages
# Assignment: Program 5 - Ruby Binary Tree Construction
# Due Date: November 1st 11:59PM
# Submitted: November 1st 3:51 PM
# Description:
#   This program reads words from standard input until the token
#   "#print" is encountered. It builds a binary search tree (BST)
#   using only alphabetic words (ignores any containing digits,
#   punctuation, or symbols). Duplicate words are discarded.
#
#   Once "#print" is read, the program prints:
#     1. The binary tree contents in level-order traversal (using a queue)
#     2. The label "LEXICAL ORDER"
#     3. The tree contents in lexical (in-order) traversal.
#
# Usage:
#   ruby bitree.rb
#   Enter words separated by spaces/newlines; type "#print" to finish.
#
# Example:
#   Input:
#     banana apple cherry apple #print
#   Output:
#     banana apple cherry
#     LEXICAL ORDER
#     apple banana cherry
############################################################

# Define a node in the binary search tree
class TreeNode
  attr_accessor :word, :left, :right

  def initialize(word)
    @word = word
    @left = nil
    @right = nil
  end
end

# Define the binary search tree class
class BinaryTree
  attr_accessor :root

  def initialize
    @root = nil
  end

  # Insert a new word into the tree
  def insert(word)
    @root = insert_recursive(@root, word)
  end

  private def insert_recursive(node, word)
    return TreeNode.new(word) if node.nil?

    if word < node.word
      node.left = insert_recursive(node.left, word)
    elsif word > node.word
      node.right = insert_recursive(node.right, word)
    end
    # duplicates are ignored automatically
    node
  end

  # Perform level-order traversal using a queue
  def level_order
    return if @root.nil?

    queue = [@root]
    output = []

    until queue.empty?
      current = queue.shift
      output << current.word
      queue << current.left if current.left
      queue << current.right if current.right
    end

    puts output.join(" ")
  end

  # Perform in-order (lexical order) traversal recursively
  def in_order(node = @root)
    return if node.nil?
    in_order(node.left)
    print "#{node.word} "
    in_order(node.right)
  end
end

# --- Main Program Execution ---

tree = BinaryTree.new

# Read words until '#print'
while word = gets
  tokens = word.strip.split(/\s+/)
  tokens.each do |token|
    if token == "#print"
      # When #print is encountered, output traversals
      tree.level_order
      puts "LEXICAL ORDER"
      tree.in_order
      puts
      exit
    elsif token =~ /^[A-Za-z]+$/  # Only accept pure alphabetic words
      tree.insert(token.downcase)
    end
  end
end
