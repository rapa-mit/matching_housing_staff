

function make_call(data, endpoint, succ_cb, fail_cb = show_error_feedback) {
  $.ajax({
    data: JSON.stringify(data),
    type : 'POST',
    dataType :'json',
    contentType: 'application/json',
    url : endpoint,
    success: succ_cb,
    error: fail_cb
  });
}

function flash_compile_button() {
  var on = function() {$('#compile-button').addClass('btn-success').removeClass('btn-dark');}
  var off = function() {$('#compile-button').removeClass('btn-success').addClass('btn-dark');}

  on();
  setTimeout(function() {off();
    setTimeout(function() {on();
      setTimeout(function() {off();
        setTimeout(function() {on();
          setTimeout(function() {off();}, 500)
        }, 100)
      }, 200);
    }, 100)
  }, 200);
}

function fluent_condition_toggled(id, negated, toggle_on) {
  flash_compile_button();

  // Disable the complement if need be
  if (toggle_on) {
    if (negated)
      $('#toggle-fluent-'+id).prop("checked", false);
    else
      $('#toggle-fluent-neg-'+id).prop("checked", false);
  }
}

function action_condition_toggled(id, negated, toggle_on) {
  flash_compile_button();

  // Disable the complement if need be
  if (toggle_on) {
    if (negated)
      $('#toggle-action-'+id).prop("checked", false);
    else
      $('#toggle-action-neg-'+id).prop("checked", false);
  }
}

function generate_condition_li(key, val) {
  var new_html = '';

  new_html += '<li class="list-group-item">\n';
  new_html += '  <div class="custom-control custom-switch">\n';
  new_html += '    <input type="checkbox" class="condition-toggle custom-control-input" id="toggle-'+key+'">\n';
  new_html += '    <label class="custom-control-label" for="toggle-'+key+'">'+val+'</label>';
  new_html += '  </div>';
  new_html += '</li>\n';

  return new_html;
}

function populate_condition_toggles() {

  var new_html = '';

  var keys = Object.keys(window.fluent_map);
  for (var i = 0; i < keys.length; i++) {
    var k = keys[i];
    new_html += generate_condition_li('fluent-'+k, window.fluent_map[k]);
    new_html += generate_condition_li('fluent-neg-'+k, 'not('+window.fluent_map[k]+')');
  }

  keys = Object.keys(window.action_map);
  for (var i = 0; i < keys.length; i++) {
    var k = keys[i];
    new_html += generate_condition_li('action-'+k, window.action_map[k]);
    new_html += generate_condition_li('action-neg-'+k, 'not('+window.action_map[k]+')');
  }

  $('#condition-list').html(new_html);

  $('.condition-toggle').change(function(event) {
    var parts = event.target.id.split('-');
    var index, negated;
    if ('neg' === parts[2]) {
      index = parts[3];
      negated = true;
    } else {
      index = parts[2];
      negated = false;
    }
    if ('fluent' === parts[1])
      fluent_condition_toggled(index, negated, event.target.checked);
    else
      action_condition_toggled(index, negated, event.target.checked);
  });
}

function build_cond_string() {
  var conds = [];
  $.each($('.condition-toggle:checked'), function(i) {
    var parts = this.id.split('-');
    var index, name;

    if ('neg' === parts[2])
      index = parts[3];
    else
      index = parts[2];

    if ('fluent' === parts[1])
      name = window.fluent_map[index];
    else
      name = window.action_map[index];

    if ('neg' === parts[2])
      conds.push('not('+name+')');
    else
      conds.push(name);
  });
  return conds.join(',');
}

function load_data() {
  console.log("Loading data...");

  var prob = $('#problem-selection').val();
  var domain = $('#domain-selection').val();
  var num_traces = parseInt($('#numTraces').val());

  var data = {
     cache: {
       prob_id: prob,
       domain: domain,
       num_traces: num_traces
     }
  };

  make_call(data, '/load-data', function(ret) {
    console.log(ret);

    $('#load-stat-traces').html(ret.data.traces.length);
    $('#load-stat-actions').html(ret.data.actions.length);
    $('#load-stat-fluents').html(ret.data.fluents.length);

    window.all_traces = ret.data.traces;
    window.all_actions = ret.data.actions;
    window.all_fluents = ret.data.fluents;

    $('#encoding-section').slideDown();
    $('#compilation-section').slideUp();
    $('#graph-section').slideUp();
    $('#distribution-section').slideUp();

  });
}

function encode_data() {
  console.log("Encoding data...");

  var aloa = $('#ALOA').prop('checked');
  var amoa = $('#AMOA').prop('checked');
  var oh = $('#OH').prop('checked');
  var imp = $('#IMP').prop('checked');

  data = {
    encoding_config: {
      ALOA: aloa,
      AMOA: amoa,
      OH: oh,
      IMP: imp
    },
    actions: window.all_actions,
    fluents: window.all_fluents,
    traces: window.all_traces
  };

  make_call(data, '/encode', function(ret) {
    console.log(ret);

    var num_vars = parseInt(ret.data.cnf.split('\n')[0].split(' ')[2]);
    var num_clauses = parseInt(ret.data.cnf.split('\n')[0].split(' ')[3]);

    $('#encode-stat-actions').html(Object.keys(ret.data.action_map).length);
    $('#encode-stat-fluents').html(Object.keys(ret.data.fluent_map).length);
    $('#encode-stat-vars').html(num_vars);
    $('#encode-stat-clauses').html(num_clauses);

    window.action_map = ret.data.action_map;
    window.fluent_map = ret.data.fluent_map;
    window.cnf = ret.data.cnf;
    window.aux_vars = ret.data.aux_vars
    window.ddnnf = null;


    populate_condition_toggles();

    $('#compilation-section').slideDown();
    $('#graph-section').slideUp();
    $('#distribution-section').slideUp();

  });

}

function compile_data() {

  // Hijack this for conditioning if we are just re-compiling
  if (window.ddnnf)
    return condition_data();

  console.log("Compiling data...");

  data = {
    action_map: window.action_map,
    fluent_map: window.fluent_map,
    aux_vars: window.aux_vars,
    cnf: window.cnf
  };

  make_call(data, '/compile', function(ret) {
    console.log(ret);

    $('#graph-section').slideDown();
    $('#distribution-section').slideDown();
    $('#agg-action-stats-section').html('');
    $('#agg-fluent-stats-section').html('');

    render_single_graph(ret.data.network);

    window.ddnnf = ret.data.ddnnf;
    window.network = ret.data.network;
    window.stats = ret.data.stats;
    window.var_map = ret.data.var_map;

  });
}

function condition_data(cond_string = build_cond_string()) {
  console.log("Conditioning data...");

  data = {
    ddnnf: window.ddnnf,
    var_map: window.var_map,
    condition: cond_string
  };

  make_call(data, '/condition', function(ret) {
    console.log(ret);
    render_single_graph(ret.data.network);

    window.ddnnf = ret.data.ddnnf;
    window.network = ret.data.network;

  });

}

function compute_distributions() {
  console.log("Computing the action and fluent distributions...");


}

$(function() {

  $('#encoding-section').hide();
  $('#compilation-section').hide();
  $('#graph-section').hide();
  $('#distribution-section').hide();

});

// method :: show feedback from backend
// note   :: from --> https://stackoverflow.com/a/14563181
function show_error_feedback(jqXHR, exception) {

    var alert_elem = $( '#errorFeedback' );
    var error_msg = "";

    if (jqXHR === 'progress')
        error_msg = exception;
    else {

        if (jqXHR === 'custom')
            error_msg += exception;

        else if (jqXHR.status === 0)
            error_msg += 'Not connected.\n Verify Network.';

        else if (jqXHR.status == 404)
            error_msg += 'Requested page not found. [404]';

        else if (jqXHR.status == 500)
            error_msg += 'Internal Server Error [500].';

        else if (jqXHR.status == 200 || exception === 'parsererror')
            error_msg += 'Requested JSON parse failed.';

        else if (exception === 'timeout')
            error_msg += 'Time out error.';

        else if (exception === 'abort')
            error_msg += 'Ajax request aborted.';

        else
            error_msg += 'Uncaught Error.\n' + jqXHR.responseText;
    }

    console.log("Error message:");
    console.log(error_msg);
}
