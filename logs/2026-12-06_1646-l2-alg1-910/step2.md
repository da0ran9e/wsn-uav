# Bước 2 của thuật toán 1 (P0-DEV 9.10), hai bản, 12 bản đồ, seed 1

- Bắt đầu: 2026-12-06 16:46:24, chạy 49 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 logs/2026-12-06_1646-l2-alg1-910/step2.py /tmp/claude-0/s/300327426531/scratchpad/forest/c467ch-s1 logs/2026-12-06_1646-l2-alg1-910/step2.json
```

**Kết quả**

```text
pl-kego-100-disc heuristic [{"source": "heuristic", "k": 3, "first": 4, "distinct_smallest": 1, "from_chains": 3, "lower_bound": 3, "sizes": {"3": 24, "4": 164, "5": 13}, "seconds": 0.14, "cells": 128, "n_covers": 4, "all_covers": true, "cover_sizes": [3], "min_differ": 2, "wall": 0.14}]
pl-kego-100-disc solver [{"heuristic": 4, "lp": 3.0, "lower_bound": 3, "milp_status": 0, "source": "MILP optimal", "k": 3, "covers": 4, "stop": "no other cover of this size", "from_chains": 0, "seconds": 0.16, "disjoint_bound": 3, "cells": 128, "n_covers": 4, "all_covers": true, "cover_sizes": [3], "min_differ": 2, "wall": 0.16}]
pl-kego-200-disc heuristic [{"source": "heuristic", "k": 7, "first": 7, "distinct_smallest": 191, "from_chains": 0, "lower_bound": 5, "sizes": {"7": 201}, "seconds": 0.18, "cells": 253, "n_covers": 8, "all_covers": true, "cover_sizes": [7], "min_differ": 4, "wall": 0.18}]
pl-kego-200-disc solver [{"heuristic": 7, "lp": 6.0, "lower_bound": 6, "milp_status": 0, "source": "MILP optimal", "k": 6, "covers": 8, "stop": "enough", "from_chains": 0, "seconds": 0.43, "disjoint_bound": 5, "cells": 253, "n_covers": 8, "all_covers": true, "cover_sizes": [6], "min_differ": 2, "wall": 0.43}]
pl-kego-400-disc heuristic [{"source": "heuristic", "k": 12, "first": 12, "distinct_smallest": 86, "from_chains": 0, "lower_bound": 10, "sizes": {"12": 86, "13": 94, "14": 20, "15": 1}, "seconds": 0.7, "cells": 500, "n_covers": 8, "all_covers": true, "cover_sizes": [12], "min_differ": 6, "wall": 0.7}]
pl-kego-400-disc solver [{"heuristic": 12, "lp": 11.333, "lower_bound": 12, "source": "heuristic, optimal by the LP bound", "k": 12, "covers": 8, "stop": "enough", "from_chains": 0, "seconds": 1.67, "disjoint_bound": 10, "cells": 500, "n_covers": 8, "all_covers": true, "cover_sizes": [12], "min_differ": 2, "wall": 1.68}]
pl-kego-816-disc heuristic [{"source": "heuristic", "k": 20, "first": 21, "distinct_smallest": 7, "from_chains": 1, "lower_bound": 17, "sizes": {"20": 7, "21": 50, "22": 75, "23": 52, "24": 16, "25": 1}, "seconds": 1.68, "cells": 895, "n_covers": 8, "all_covers": true, "cover_sizes": [20], "min_differ": 2, "wall": 1.68}]
pl-kego-816-disc solver [{"heuristic": 21, "lp": 18.333, "lower_bound": 19, "milp_status": 0, "source": "MILP optimal", "k": 19, "covers": 8, "stop": "enough", "from_chains": 0, "seconds": 4.45, "disjoint_bound": 17, "cells": 895, "n_covers": 8, "all_covers": true, "cover_sizes": [19], "min_differ": 2, "wall": 4.46}]
pl-algonquin-100-disc heuristic [{"source": "heuristic", "k": 4, "first": 4, "distinct_smallest": 32, "from_chains": 0, "lower_bound": 4, "sizes": {"4": 187, "5": 14}, "seconds": 0.09, "cells": 125, "n_covers": 8, "all_covers": true, "cover_sizes": [4], "min_differ": 2, "wall": 0.09}]
pl-algonquin-100-disc solver [{"heuristic": 4, "lp": 4.0, "lower_bound": 4, "source": "heuristic, optimal by the LP bound", "k": 4, "covers": 8, "stop": "enough", "from_chains": 0, "seconds": 0.18, "disjoint_bound": 4, "cells": 125, "n_covers": 8, "all_covers": true, "cover_sizes": [4], "min_differ": 2, "wall": 0.18}]
pl-algonquin-200-disc heuristic [{"source": "heuristic", "k": 7, "first": 8, "distinct_smallest": 77, "from_chains": 0, "lower_bound": 5, "sizes": {"7": 80, "8": 119, "9": 2}, "seconds": 0.32, "cells": 254, "n_covers": 8, "all_covers": true, "cover_sizes": [7], "min_differ": 3, "wall": 0.32}]
pl-algonquin-200-disc solver [{"heuristic": 8, "lp": 7.0, "lower_bound": 7, "milp_status": 0, "source": "MILP optimal", "k": 7, "covers": 8, "stop": "enough", "from_chains": 0, "seconds": 0.63, "disjoint_bound": 5, "cells": 254, "n_covers": 8, "all_covers": true, "cover_sizes": [7], "min_differ": 2, "wall": 0.64}]
pl-algonquin-400-disc heuristic [{"source": "heuristic", "k": 10, "first": 11, "distinct_smallest": 8, "from_chains": 1, "lower_bound": 8, "sizes": {"10": 8, "11": 60, "12": 96, "13": 32, "14": 5}, "seconds": 0.56, "cells": 510, "n_covers": 8, "all_covers": true, "cover_sizes": [10], "min_differ": 2, "wall": 0.56}]
pl-algonquin-400-disc solver [{"heuristic": 11, "lp": 10.0, "lower_bound": 10, "milp_status": 0, "source": "MILP optimal", "k": 10, "covers": 8, "stop": "enough", "from_chains": 0, "seconds": 1.81, "disjoint_bound": 8, "cells": 510, "n_covers": 8, "all_covers": true, "cover_sizes": [10], "min_differ": 4, "wall": 1.82}]
pl-algonquin-816-disc heuristic [{"source": "heuristic", "k": 19, "first": 22, "distinct_smallest": 2, "from_chains": 6, "lower_bound": 13, "sizes": {"19": 2, "20": 25, "21": 58, "22": 76, "23": 34, "24": 6}, "seconds": 2.01, "cells": 904, "n_covers": 8, "all_covers": true, "cover_sizes": [19], "min_differ": 2, "wall": 2.01}]
pl-algonquin-816-disc solver [{"heuristic": 22, "lp": 17.25, "lower_bound": 18, "milp_status": 0, "source": "MILP optimal", "k": 18, "covers": 8, "stop": "enough", "from_chains": 0, "seconds": 11.06, "disjoint_bound": 13, "cells": 904, "n_covers": 8, "all_covers": true, "cover_sizes": [18], "min_differ": 11, "wall": 11.07}]
pl-bausau-100-disc heuristic [{"source": "heuristic", "k": 3, "first": 3, "distinct_smallest": 22, "from_chains": 0, "lower_bound": 2, "sizes": {"3": 201}, "seconds": 0.1, "cells": 119, "n_covers": 8, "all_covers": true, "cover_sizes": [3], "min_differ": 2, "wall": 0.1}]
pl-bausau-100-disc solver [{"heuristic": 3, "lp": 3.0, "lower_bound": 3, "source": "heuristic, optimal by the LP bound", "k": 3, "covers": 8, "stop": "enough", "from_chains": 0, "seconds": 0.29, "disjoint_bound": 2, "cells": 119, "n_covers": 8, "all_covers": true, "cover_sizes": [3], "min_differ": 2, "wall": 0.29}]
pl-bausau-200-disc heuristic [{"source": "heuristic", "k": 5, "first": 6, "distinct_smallest": 74, "from_chains": 0, "lower_bound": 4, "sizes": {"5": 119, "6": 75, "7": 7}, "seconds": 0.22, "cells": 244, "n_covers": 8, "all_covers": true, "cover_sizes": [5], "min_differ": 2, "wall": 0.22}]
pl-bausau-200-disc solver [{"heuristic": 6, "lp": 5.0, "lower_bound": 5, "milp_status": 0, "source": "MILP optimal", "k": 5, "covers": 8, "stop": "enough", "from_chains": 0, "seconds": 0.53, "disjoint_bound": 4, "cells": 244, "n_covers": 8, "all_covers": true, "cover_sizes": [5], "min_differ": 2, "wall": 0.54}]
pl-bausau-400-disc heuristic [{"source": "heuristic", "k": 10, "first": 11, "distinct_smallest": 63, "from_chains": 0, "lower_bound": 7, "sizes": {"10": 63, "11": 110, "12": 26, "13": 2}, "seconds": 0.59, "cells": 500, "n_covers": 8, "all_covers": true, "cover_sizes": [10], "min_differ": 5, "wall": 0.59}]
pl-bausau-400-disc solver [{"heuristic": 11, "lp": 9.0, "lower_bound": 9, "milp_status": 0, "source": "MILP optimal", "k": 9, "covers": 8, "stop": "enough", "from_chains": 0, "seconds": 3.62, "disjoint_bound": 7, "cells": 500, "n_covers": 8, "all_covers": true, "cover_sizes": [9], "min_differ": 5, "wall": 3.62}]
pl-bausau-816-disc heuristic [{"source": "heuristic", "k": 16, "first": 19, "distinct_smallest": 1, "from_chains": 7, "lower_bound": 10, "sizes": {"16": 1, "17": 13, "18": 68, "19": 64, "20": 47, "21": 8}, "seconds": 1.17, "cells": 886, "n_covers": 8, "all_covers": true, "cover_sizes": [16], "min_differ": 2, "wall": 1.17}]
pl-bausau-816-disc solver [{"heuristic": 19, "lp": 14.5, "lower_bound": 15, "milp_status": 0, "source": "MILP optimal", "k": 15, "covers": 8, "stop": "enough", "from_chains": 0, "seconds": 12.59, "disjoint_bound": 10, "cells": 886, "n_covers": 8, "all_covers": true, "cover_sizes": [15], "min_differ": 7, "wall": 12.6}]
```
