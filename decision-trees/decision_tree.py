
import csv
import math
from posixpath import split
import random
from re import A

from numpy import double


def read_data(csv_path):
    """Read in the training data from a csv file.
    
    The examples are returned as a list of Python dictionaries, with column names as keys.
    """
    examples = []
    with open(csv_path, 'r') as csv_file:
        csv_reader = csv.DictReader(csv_file)
        for example in csv_reader:
            for k, v in example.items():
                if v == '':
                    example[k] = None
                else:
                    try:
                        example[k] = float(v)
                    except ValueError:
                         example[k] = v
            examples.append(example)
    return examples


def train_test_split(examples, test_perc):
    """Randomly data set (a list of examples) into a training and test set."""
    test_size = round(test_perc*len(examples))    
    shuffled = random.sample(examples, len(examples))
    return shuffled[test_size:], shuffled[:test_size]


class TreeNodeInterface():
    """Simple "interface" to ensure both types of tree nodes must have a classify() method."""
    def classify(self, example): 
        raise NotImplementedError


class DecisionNode(TreeNodeInterface):
    """Class representing an internal node of a decision tree."""

    def __init__(self, test_attr_name, test_attr_threshold, child_lt, child_ge, miss_lt):
        """Constructor for the decision node.  Assumes att values are continuous.

        Args:
            test_attr_name: column name of the att being used to split data
            test_attr_threshold: value used for splitting
            child_lt: DecisionNode or LeafNode representing examples with test_attr_name
                values that are less than test_attr_threshold
            child_ge: DecisionNode or LeafNode representing examples with test_attr_name
                values that are greater than or equal to test_attr_threshold
            miss_lt: True if nodes with a missing value for the test att should be 
                handled by child_lt, False for child_ge                 
        """    
        self.test_attr_name = test_attr_name  
        self.test_attr_threshold = test_attr_threshold 
        self.child_ge = child_ge
        self.child_lt = child_lt
        self.miss_lt = miss_lt

    def classify(self, example):
        """Classify an example based on its test att value.
        
        Args:
            example: a dictionary { attr name -> value } representing a data instance

        Returns: a class label and probability as tuple
        """
        test_val = example[self.test_attr_name]
        if test_val is None:
            child_miss = self.child_lt if self.miss_lt else self.child_ge
            return child_miss.classify(example)
        elif test_val < self.test_attr_threshold:
            return self.child_lt.classify(example)
        else:
            return self.child_ge.classify(example)

    def __str__(self):
        return "test: {} < {:.4f}".format(self.test_attr_name, self.test_attr_threshold) 


class LeafNode(TreeNodeInterface):
    """Class representing a leaf node of a decision tree.  Holds the predicted class."""

    def __init__(self, pred_class, pred_class_count, total_count):
        """Constructor for the leaf node.

        Args:
            pred_class: class label for the majority class that this leaf represents
            pred_class_count: number of training instances represented by this leaf node
            total_count: the total number of training instances used to build the leaf node
        """    
        self.pred_class = pred_class
        self.pred_class_count = pred_class_count
        self.total_count = total_count
        self.prob = pred_class_count / total_count  # probability of having the class label

    def classify(self, example):
        """Classify an example.
        
        Args:
            example: a dictionary { attr name -> value } representing a data instance

        Returns: a class label and probability as tuple as stored in this leaf node.  This will be
            the same for all examples!
        """
        return self.pred_class, self.prob

    def __str__(self):
        return "leaf {} {}/{}={:.2f}".format(self.pred_class, self.pred_class_count, 
                                             self.total_count, self.prob)


class DecisionTree:
    """Class representing a decision tree model."""

    def __init__(self, examples, id_name, class_name, min_leaf_count=1):
        """Constructor for the decision tree model.  Calls learn_tree().

        Args:
            examples: training data to use for tree learning, as a list of dictionaries
            id_name: the name of an identifier att (ignored by learn_tree() function)
            class_name: the name of the class label att (assumed categorical)
            min_leaf_count: the minimum number of training examples represented at a leaf node
        """
        self.id_name = id_name
        self.class_name = class_name
        self.min_leaf_count = min_leaf_count

        # build the tree!
        self.root = self.learn_tree(examples)  

    def learn_tree(self, examples):
        """Build the decision tree based on entropy and information gain.
        
        Args:
            examples: training data to use for tree learning, as a list of dictionaries.  The
                att stored in self.id_name is ignored, and self.class_name is consided
                the class label.
        
        Returns: a DecisionNode or LeafNode representing the tree
        """
        #
        # fill in the function body here!
        #
        # for e in examples:
        #     print(e.get('first'))
        totalSampleSize = len(examples)
        rooted = False
        root = self.makeTree(examples, None, totalSampleSize, 0, rooted)
        return root


    def makeTree(self, examples, parent, totalSampleSize, iterations, rooted):
        
        iterations += 1
        #get the 2 lists in the best split
        bestInfoGain, splitVal, splittingAttribute, split1, split2, totalSampleSize, changed, skipped = self.getBestSplit(examples, totalSampleSize)
        # print(splittingAttribute, splitVal, len(split1), len(split2))
        # print(split2)
        #create miss variable
        miss = False
        if(len(split1) <= len(split2)):
            miss = True

        # #if first iteration then set root to parent
        label, count, total = DecisionTree.largestGrowthType(self, examples, skipped)
        
        if(len(split1) < self.min_leaf_count or len(split2) < self.min_leaf_count):
            leaf = LeafNode(label, count, total)
            if(rooted == False):
                print("LEAF ROOT")
                self.root = leaf
                parent = self.root
                rooted = True
            return leaf

        if rooted == False:
            rooted = True
            print("D ROOT")
            self.root = DecisionNode(splittingAttribute, splitVal, None, None, miss)
            parent = self.root

        #data for making leaf nodes
        

        #base case if minimum threshhold for examples not met then make a leaf node

        # if(changed == False):
        #     leaf = LeafNode(label, count, total)
        #     return leaf

        if(bestInfoGain == 0):
            leaf = LeafNode(label, count, total)
            if(rooted == False):
                print("LEAF ROOT")
                self.root = leaf
                parent = self.root
                rooted = True
            return leaf
        

        allSame = True
        for ex in examples:
            if ex[splittingAttribute] != splitVal:
                allSame = False
        
        if allSame:
            leaf = LeafNode(label, count, total)
            if(rooted == False):
                print("LEAF ROOT")
                self.root = leaf
                parent = self.root
                rooted = True
            return leaf
        
        #initialize parent node passed down
        parent = DecisionNode(splittingAttribute, splitVal, None, None, miss)
        #recurse left and right nodes
        
        parent.child_ge = self.makeTree(split2, parent.child_ge, totalSampleSize, iterations, rooted)
        parent.child_lt = self.makeTree(split1, parent.child_lt, totalSampleSize, iterations, rooted)
        return parent
        
    
    def getBestSplit(self, examples, totalSampleSize):
        
        ent = DecisionTree.entropy(self, examples, totalSampleSize)
        infoGain = 0
        bestInfoGain = 0
        splitVal = 0
        splittingAttribute = ""
        splitOne = []
        splitTwo = []
        changed = False
        
        for example in examples:
            for att in example:
                ignore = False
                
                if(att != self.id_name and att != self.class_name):
                        
                    inforGain, split1, split2, splitValue, attToSplitOn, ignore, skipped = DecisionTree.infoGain(self, example, att, examples, ent, totalSampleSize)
                
                    if ignore:
                        # print("IGNORED", inforGain, splitValue, attToSplitOn)
                        continue
                
                    if(len(split1) < self.min_leaf_count or len(split2) < self.min_leaf_count):
                        continue

                    if inforGain > bestInfoGain:
                        changed = True
                        bestInfoGain = inforGain
                        splitVal = splitValue
                        splittingAttribute = attToSplitOn
                        splitOne = split1
                        splitTwo = split2
            
        return bestInfoGain, splitVal, splittingAttribute, splitOne, splitTwo, totalSampleSize, changed, skipped


    def largestGrowthType(self, examples, skipped):
        entries = {}
        for entry in examples:
            att = entry.get(self.class_name)
            if att not in entries:
                entries[entry.get(self.class_name)] = 1
            else:
                entries[entry.get(self.class_name)] += 1
        
        largest = 0
        name = ""
        for e in entries:
            if(entries[e] >= largest):
                largest = entries[e]
                name = e
        return name, largest, len(examples) - skipped
            

    def classify(self, example):
        """Perform inference on a single example.

        Args:
            example: the instance being classified

        Returns: a tuple containing a class label and a probability
        """
        node = self.root
        if(type(example) == LeafNode):
            return LeafNode.classify(example, example)
        
        while(type(node) != LeafNode):
            
            label = node.test_attr_name
            prob = node.test_attr_threshold
            
            if(example.get(label) == None):
                if(node.miss_lt):
                    
                    node = node.child_lt
                    print("MISS GE", node)
                else:
                    
                    node = node.child_lt
                    print("MISS LT", node)

            elif(example.get(label) >= prob):
                print("GE")
                node = node.child_ge
            else:
                print("LT")
                node = node.child_lt
        
        n = LeafNode.classify(node, node)
        print(n)
        return n
    
    def infoGain(self, example, attributeToSplitOn, examples, entropy, totalSampleSize):
        if(attributeToSplitOn == self.class_name or attributeToSplitOn == self.id_name):
            ignore = True
        splitValue = example.get(attributeToSplitOn)
        sampleSize = len(examples)
        split1 = []
        split2 = []
        ignore = False
        numNodesSkipped = 0
        for ex in examples:
            
            if ex.get(attributeToSplitOn) != None and splitValue != None:
                if ex.get(attributeToSplitOn) < splitValue:
                    split1.append(ex)
                if ex.get(attributeToSplitOn) >= splitValue:
                    split2.append(ex)
            else:
                ignore = True
                numNodesSkipped += 1

        infoGain = entropy - ((((len(split1)/totalSampleSize))*(DecisionTree.entropy(self, split1, totalSampleSize))) + 
        ((len(split2)/totalSampleSize)*(DecisionTree.entropy(self, split2, totalSampleSize))))

        # print(infoGain, attributeToSplitOn, splitValue)
        return infoGain, split1, split2, splitValue, attributeToSplitOn, ignore, numNodesSkipped



    def entropy(self, examples, totalSampleSize):
        total = len(examples)
        e = 0
        attributeCount = {}
        for example in examples:
            att = example.get(self.class_name)
            if att not in attributeCount:
                attributeCount[example.get(self.class_name)] = 1
            else:
                attributeCount[example.get(self.class_name)] += 1

        for att in attributeCount:
            if attributeCount[att] != 0:
                val = attributeCount[att]
                # print(val, "VAL")
                val = val / total
                # print(total, "TOTAL")
                attributeCount[att] = -(val * math.log2(val))
                # print(attributeCount[att], "FINAL")
            else:
                continue
        for a in attributeCount:
            e += attributeCount[a]

        return e




    def __str__(self):
        """String representation of tree, calls _ascii_tree()."""
        ln_bef, ln, ln_aft = self._ascii_tree(self.root)
        return "\n".join(ln_bef + [ln] + ln_aft)

    def _ascii_tree(self, node):
        """Super high-tech tree-printing ascii-art madness."""
        indent = 6  # adjust this to decrease or increase width of output 
        if type(node) == LeafNode:
            return [""], "leaf {} {}/{}={:.2f}".format(node.pred_class, node.pred_class_count, node.total_count, node.prob), [""]  
        else:
            child_ln_bef, child_ln, child_ln_aft = self._ascii_tree(node.child_ge)
            lines_before = [ " "*indent*2 + " " + " "*indent + line for line in child_ln_bef ]            
            lines_before.append(" "*indent*2 + u'\u250c' + " >={}----".format(node.test_attr_threshold) + child_ln)
            lines_before.extend([ " "*indent*2 + "|" + " "*indent + line for line in child_ln_aft ])

            line_mid = node.test_attr_name
            
            child_ln_bef, child_ln, child_ln_aft = self._ascii_tree(node.child_lt)
            lines_after = [ " "*indent*2 + "|" + " "*indent + line for line in child_ln_bef ]
            lines_after.append(" "*indent*2 + u'\u2514' + "- <{}----".format(node.test_attr_threshold) + child_ln)
            lines_after.extend([ " "*indent*2 + " " + " "*indent + line for line in child_ln_aft ])

            return lines_before, line_mid, lines_after


def test_model(model, test_examples, label_ordering):
    """Test the tree on the test set and see how we did."""
    correct = 0
    almost = 0  # within one level of correct answer
    test_act_pred = {}
    for example in test_examples:
        actual = example[model.class_name]
        pred, prob = model.classify(example)
        print("{:30} pred {:15} ({:.2f}), actual {:15} {}".format(example[model.id_name] + ':', 
                                                            "'" + pred + "'", prob, 
                                                            "'" + actual + "'",
                                                            '*' if pred == actual else ''))
        if pred == actual:
            correct += 1
        if abs(label_ordering.index(pred) - label_ordering.index(actual)) < 2:
            almost += 1
        test_act_pred[(actual, pred)] = test_act_pred.get((actual, pred), 0) + 1 

    acc = correct/len(test_examples)
    near_acc = almost/len(test_examples)
    return acc, near_acc, test_act_pred


def confusion4x4(labels, vals):
    """Create an normalized predicted vs. actual confusion matrix for four classes."""
    n = sum([ v for v in vals.values() ])
    abbr = [ "".join(w[0] for w in lab.split()) for lab in labels ]
    s =  ""
    s += " actual ___________________________________  \n"
    for ab, labp in zip(abbr, labels):
        row = [ vals.get((labp, laba), 0)/n for laba in labels ]
        s += "       |        |        |        |        | \n"
        s += "  {:^4s} | {:5.2f}  | {:5.2f}  | {:5.2f}  | {:5.2f}  | \n".format(ab, *row)
        s += "       |________|________|________|________| \n"
    s += "          {:^4s}     {:^4s}     {:^4s}     {:^4s} \n".format(*abbr)
    s += "                     predicted \n"
    return s


#############################################

if __name__ == '__main__':

    path_to_csv = 'basic_tree_data.csv'
    id_attr_name = 'id'
    class_attr_name = 'cls'
    label_ordering = ['neg', 'pos']  # used to count "almost" right
    min_examples = 1  # minimum number of examples for a leaf node

    # read in the data
    examples = read_data(path_to_csv)
    train_examples, test_examples = train_test_split(examples, 1)

    # learn a tree from the training set
    #should be train_examples not examples
    tree = DecisionTree(examples, id_attr_name, class_attr_name, min_examples)

    # test the tree on the test set and see how we did
    acc, near_acc, test_act_pred = test_model(tree, test_examples, label_ordering)

    # print some stats
    print("\naccuracy: {:.2f}".format(acc))
    print("almost:   {:.2f}\n".format(near_acc))

    # visualize the results and tree in sweet, 8-bit text
    # print(confusion4x4(label_ordering, test_act_pred))
    print(tree) 
